"""SQLite state plus an immutable content-addressed object store.

Retrieval rows, record versions and stage-ledger rows are append-only (enforced by triggers).
Raw payloads are written only when the source's rights.storagePermitted is true; otherwise the
retrieval row keeps URL, status and SHA-256 but no body.
"""

import json
import os
import sqlite3
import stat
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS retrievals (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  source_id TEXT NOT NULL, url TEXT NOT NULL, requested_at TEXT NOT NULL,
  outcome TEXT NOT NULL, http_status INTEGER, attempts INTEGER NOT NULL,
  sha256 TEXT, bytes INTEGER, stored INTEGER NOT NULL DEFAULT 0,
  etag TEXT, last_modified TEXT, record_count INTEGER,
  rights_status TEXT, license_id TEXT, terms_checked_on TEXT, registry_sha256 TEXT, error TEXT
);
CREATE INDEX IF NOT EXISTS retrievals_source ON retrievals(source_id, id);
CREATE TABLE IF NOT EXISTS source_state (
  source_id TEXT PRIMARY KEY, last_attempt_at TEXT, last_success_at TEXT, last_outcome TEXT,
  consecutive_failures INTEGER NOT NULL DEFAULT 0, circuit_open_until TEXT,
  etag TEXT, last_modified TEXT, last_sha256 TEXT
);
CREATE TABLE IF NOT EXISTS records (
  record_key TEXT PRIMARY KEY, source_id TEXT NOT NULL, source_record_id TEXT NOT NULL,
  work_key TEXT, dedupe_key TEXT NOT NULL, content_hash TEXT NOT NULL, normalized_json TEXT NOT NULL,
  stage TEXT NOT NULL DEFAULT 'raw_candidate',
  first_retrieval INTEGER NOT NULL, last_seen_retrieval INTEGER NOT NULL, last_seen_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS records_dedupe ON records(dedupe_key);
CREATE INDEX IF NOT EXISTS records_work ON records(work_key);
CREATE TABLE IF NOT EXISTS record_versions (
  record_key TEXT NOT NULL, content_hash TEXT NOT NULL, retrieval_id INTEGER NOT NULL, normalized_json TEXT NOT NULL,
  PRIMARY KEY (record_key, content_hash)
);
CREATE TABLE IF NOT EXISTS stage_ledger (
  id INTEGER PRIMARY KEY AUTOINCREMENT, record_key TEXT NOT NULL, content_hash TEXT NOT NULL,
  from_stage TEXT, to_stage TEXT NOT NULL, actor TEXT NOT NULL, actor_kind TEXT NOT NULL,
  ai_assisted INTEGER NOT NULL DEFAULT 0, receipt TEXT, at TEXT NOT NULL
);
"""

IMMUTABLE = ("retrievals", "record_versions", "stage_ledger")


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Store:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.objects = self.directory / "objects"
        self.objects.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(self.directory / "collection.sqlite3"))
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        for table in IMMUTABLE:
            for verb in ("UPDATE", "DELETE"):
                self.db.execute(
                    "CREATE TRIGGER IF NOT EXISTS {t}_no_{v} BEFORE {V} ON {t} "
                    "BEGIN SELECT RAISE(ABORT, '{t} is append-only'); END".format(t=table, v=verb.lower(), V=verb)
                )
        self.db.commit()

    def close(self):
        self.db.close()

    def object_path(self, sha256):
        return self.objects / sha256[:2] / sha256

    def save_object(self, sha256, stream):
        """Write once; an existing object is never rewritten. Returns True when newly written."""
        path = self.object_path(sha256)
        if path.exists():
            return False
        path.parent.mkdir(parents=True, exist_ok=True)
        stream.seek(0)
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        try:
            fd = os.open(str(path), flags, 0o444)
        except FileExistsError:
            return False
        with os.fdopen(fd, "wb") as handle:
            while True:
                chunk = stream.read(1 << 20)
                if not chunk:
                    break
                handle.write(chunk)
        os.chmod(str(path), stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
        return True

    def add_retrieval(self, **fields):
        columns = ",".join(fields)
        marks = ",".join("?" for _ in fields)
        cursor = self.db.execute("INSERT INTO retrievals({}) VALUES ({})".format(columns, marks), tuple(fields.values()))
        return cursor.lastrowid

    def state(self, source_id):
        row = self.db.execute("SELECT * FROM source_state WHERE source_id=?", (source_id,)).fetchone()
        return dict(row) if row else {"source_id": source_id, "consecutive_failures": 0}

    def update_state(self, source_id, **fields):
        self.db.execute("INSERT OR IGNORE INTO source_state(source_id) VALUES (?)", (source_id,))
        sets = ",".join("{}=?".format(k) for k in fields)
        self.db.execute("UPDATE source_state SET {} WHERE source_id=?".format(sets), tuple(fields.values()) + (source_id,))

    def ledger(self, record_key, content_hash, from_stage, to_stage, actor, actor_kind, ai_assisted, receipt, at=None):
        self.db.execute(
            "INSERT INTO stage_ledger(record_key,content_hash,from_stage,to_stage,actor,actor_kind,ai_assisted,receipt,at) "
            "VALUES (?,?,?,?,?,?,?,?,?)",
            (record_key, content_hash, from_stage, to_stage, actor, actor_kind, int(ai_assisted), receipt, at or utc_now()),
        )

    def upsert_record(self, source_id, normalized, content_hash, retrieval_id, now):
        """Return 'new', 'changed' or 'unchanged'. Changed content demotes the record to raw_candidate."""
        key = "{}:{}".format(source_id, normalized["sourceRecordId"])
        blob = json.dumps(normalized, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        row = self.db.execute("SELECT content_hash, stage FROM records WHERE record_key=?", (key,)).fetchone()
        if row is None:
            self.db.execute(
                "INSERT INTO records(record_key,source_id,source_record_id,work_key,dedupe_key,content_hash,normalized_json,"
                "first_retrieval,last_seen_retrieval,last_seen_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (key, source_id, normalized["sourceRecordId"], normalized.get("workKey"), normalized["dedupeKey"],
                 content_hash, blob, retrieval_id, retrieval_id, now))
            self.db.execute("INSERT INTO record_versions VALUES (?,?,?,?)", (key, content_hash, retrieval_id, blob))
            self.ledger(key, content_hash, None, "raw_candidate", "collector", "script", False, "retrieval:{}".format(retrieval_id), now)
            return "new"
        if row["content_hash"] == content_hash:
            self.db.execute("UPDATE records SET last_seen_retrieval=?, last_seen_at=? WHERE record_key=?", (retrieval_id, now, key))
            return "unchanged"
        self.db.execute(
            "UPDATE records SET work_key=?,dedupe_key=?,content_hash=?,normalized_json=?,stage='raw_candidate',"
            "last_seen_retrieval=?,last_seen_at=? WHERE record_key=?",
            (normalized.get("workKey"), normalized["dedupeKey"], content_hash, blob, retrieval_id, now, key))
        self.db.execute("INSERT OR IGNORE INTO record_versions VALUES (?,?,?,?)", (key, content_hash, retrieval_id, blob))
        if row["stage"] != "raw_candidate":
            self.ledger(key, content_hash, row["stage"], "raw_candidate", "collector", "script", False,
                        "content changed; prior review no longer applies", now)
        return "changed"

    def duplicate_groups(self):
        rows = self.db.execute(
            "SELECT dedupe_key, group_concat(record_key, '|') AS keys, count(*) AS n FROM records "
            "GROUP BY dedupe_key HAVING n > 1 ORDER BY dedupe_key").fetchall()
        return [{"dedupeKey": r["dedupe_key"], "recordKeys": sorted(r["keys"].split("|"))} for r in rows]
