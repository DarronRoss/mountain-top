"""Gate for Washington research import batches.

Schema v1 is preserved: v1 batches that validated before still validate. The gate adds the checks that the
JSON Schema cannot express (key consistency, held keys, duplicates, provenance links) and only then allows
records into the raw_candidate lane.
"""

import hashlib
import json
from pathlib import Path

from . import jsonschema_lite
from .parsers import content_hash, normalize_url
from .registry import REPO_ROOT, read_json
from .stages import HELD_WORK_KEYS
from .store import utc_now

SCHEMA_PATH = REPO_ROOT / "research" / "washington-import.schema.json"
QUEUE_PATH = REPO_ROOT / "research" / "sprint02-candidate-review-queue.json"
IMPORT_SOURCE_ID = "washington-import"


def _existing_queue_urls():
    urls = {}
    if QUEUE_PATH.exists():
        for item in read_json(QUEUE_PATH).get("items", []):
            for evidence in item.get("sourceEvidence", []):
                if evidence.get("url"):
                    urls[normalize_url(evidence["url"])] = item["workKey"]
    return urls


def _held_keys(batch):
    held = set(HELD_WORK_KEYS)
    held |= set(batch.get("priorityTargets", {}).get("heldKeysExcluded", []))
    if QUEUE_PATH.exists():
        held |= set(read_json(QUEUE_PATH).get("heldEvidenceExcluded", []))
    return held


def validate_batch(batch, geography, store=None):
    """Return {'errors': [...], 'warnings': [...]}; the batch is acceptable only when errors is empty."""
    errors = jsonschema_lite.errors(batch, read_json(SCHEMA_PATH))
    warnings = []
    if errors:
        return {"errors": errors, "warnings": warnings}
    held = _held_keys(batch)
    queue_urls = _existing_queue_urls()
    records = batch["records"]
    seen_sources, seen_urls = {}, {}

    def check_dedup(label, record, url):
        dedup = record.get("deduplication")
        if dedup is None:
            warnings.append("{}: no deduplication block (optional in schema v1 for opportunity programs)".format(label))
            normalized = normalize_url(url)
        else:
            normalized = normalize_url(dedup["normalizedUrl"])
            if normalized != normalize_url(url):
                errors.append("{}: deduplication.normalizedUrl does not match the source URL".format(label))
            if dedup["canonicalSourceId"] in seen_sources:
                errors.append("{}: duplicates {} inside this batch".format(label, seen_sources[dedup["canonicalSourceId"]]))
            seen_sources.setdefault(dedup["canonicalSourceId"], label)
        if normalized in seen_urls and seen_urls[normalized] != label:
            errors.append("{}: same normalized URL as {}".format(label, seen_urls[normalized]))
        seen_urls.setdefault(normalized, label)
        known = queue_urls.get(normalized)
        if store is not None:
            own = "{}:{}".format(IMPORT_SOURCE_ID, dedup["canonicalSourceId"]) if dedup else None
            if store.db.execute("SELECT 1 FROM records WHERE dedupe_key=? AND record_key IS NOT ?", ("url:" + normalized, own)).fetchone():
                known = known or "collection store"
        if known and dedup is not None and dedup["existingMatch"] == "none":
            errors.append("{}: declares existingMatch 'none' but the URL already exists ({})".format(label, known))
        return normalized

    for index, rec in enumerate(records["historicalCandidates"]):
        label = "historicalCandidates[{}]".format(index)
        place, year = rec["workKey"].split(":")
        if rec["placeId"] != place:
            errors.append("{}: placeId does not match workKey".format(label))
        if rec["checkpoint"] != int(year):
            errors.append("{}: checkpoint does not match workKey year".format(label))
        if place not in geography["cities"] and place not in geography["states"]:
            errors.append("{}: unknown place {}".format(label, place))
        if int(year) not in geography["years"]:
            errors.append("{}: {} is not one of the 23 checkpoints".format(label, year))
        if rec["workKey"] in held:
            errors.append("{}: work key {} is held and excluded".format(label, rec["workKey"]))
        check_dedup(label, rec, rec["source"]["url"])
    for index, rec in enumerate(records["stateMetrics"]):
        label = "stateMetrics[{}]".format(index)
        check_dedup(label, rec, rec["source"]["url"])
    for index, rec in enumerate(records["opportunityPrograms"]):
        label = "opportunityPrograms[{}]".format(index)
        check_dedup(label, rec, rec["officialUrl"])
    for group in ("historicalCandidates", "stateMetrics", "opportunityPrograms"):
        for index, rec in enumerate(records[group]):
            ref = rec.get("retrieval")
            if ref and store is not None:
                row = store.db.execute("SELECT source_id, sha256 FROM retrievals WHERE id=?", (ref["retrievalId"],)).fetchone()
                if row is None or row["source_id"] != ref["sourceId"] or row["sha256"] != ref["sha256"]:
                    errors.append("{}[{}]: retrieval reference does not match an immutable retrieval record".format(group, index))
    return {"errors": errors, "warnings": warnings}


def _normalized(kind, rec):
    base = {"institution": None, "raw": rec}
    if kind == "historicalCandidates":
        url = rec["source"]["url"]
        base.update(sourceRecordId=rec["deduplication"]["canonicalSourceId"], title=rec["source"]["title"], objectUrl=url,
                    date=rec["source"]["actualDate"], institution=rec["source"]["institution"], workKey=rec["workKey"],
                    itemRights={"status": rec["rights"]["status"], "displayMode": rec["rights"]["displayMode"], "basis": "import batch"})
    elif kind == "stateMetrics":
        url = rec["source"]["url"]
        base.update(sourceRecordId="{}:{}:{}".format(rec["stateFips"], rec["metric"], rec["observationPeriod"]), title=rec["metric"],
                    objectUrl=url, institution=rec["source"]["institution"], itemRights={"status": "unverified", "displayMode": "link-only", "basis": "import batch"})
    else:
        url = rec["officialUrl"]
        base.update(sourceRecordId=rec["id"], title=rec["title"], objectUrl=url, institution=rec["operator"],
                    itemRights={"status": "unverified", "displayMode": "link-only", "basis": "import batch"})
    base["dedupeKey"] = "url:" + normalize_url(url)
    return {k: v for k, v in base.items() if v is not None}


def import_batch(store, batch, batch_bytes, geography, label="batch"):
    """Validate, then record the batch as one retrieval and raw candidates. Raises on any error."""
    result = validate_batch(batch, geography, store)
    if result["errors"]:
        raise ValueError("Import refused: " + "; ".join(result["errors"][:10]))
    now = utc_now()
    digest = hashlib.sha256(batch_bytes).hexdigest()
    total = sum(len(batch["records"][g]) for g in batch["records"])
    with store.db:
        rid = store.add_retrieval(source_id=IMPORT_SOURCE_ID, url="file:" + label, requested_at=now, outcome="imported", attempts=1,
                                  sha256=digest, bytes=len(batch_bytes), stored=0, record_count=total)
        counts = {"new": 0, "changed": 0, "unchanged": 0}
        for group in ("historicalCandidates", "stateMetrics", "opportunityPrograms"):
            for rec in batch["records"][group]:
                normalized = _normalized(group, rec)
                counts[store.upsert_record(IMPORT_SOURCE_ID, normalized, content_hash(normalized), rid, now)] += 1
    return {"retrievalId": rid, "sha256": digest, "warnings": result["warnings"], **counts}
