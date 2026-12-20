"""Build a deduplicated evidence backlog and a public-safe production report."""

import argparse
import hashlib
import importlib.util
import json
import os
import re
import sqlite3
import subprocess
from datetime import datetime, timezone
from pathlib import Path


INPUTS = (
    "data/wealth-validation-queue.json",
    "data/state-economic-evidence.json",
    "data/us-opportunities-state-baseline.json",
    "data/us-opportunity-program-pilot.json",
    "data/public-refresh-manifest.json",
    "data/wealth-profile-anchors.json",
    "data/london-chapters.js",
    "data/evidence.js",
    "project/global-cities-queue.json",
    "project/wave1-queue.json",
    "project/ATLAS_MATRIX.md",
    "scripts/production_report.py",
    "scripts/refresh_public_sources.py",
    "scripts/source-batch.py",
    ".github/workflows/wave1-evidence.yml",
)

BLOCKERS = [
    "Household evidence across 5,175 planned profiles is not countable from a normalized per-profile acceptance registry; aggregate state statistics are not household profiles.",
    "Source inventories and candidate records do not constitute independent historical or editorial acceptance.",
    "Automated public refresh currently caches only the official 2025 Census ACS table files and poverty report; no refreshed source is promoted into the application.",
    "Scheduled and manual workflow events require this workflow to be present on the default branch (main); owner review and merge are not performed by this workflow.",
]


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def source_inputs(root):
    paths = [root / item for item in INPUTS]
    paths.extend(sorted((root / "project").glob("global-*-candidate-ledger.json")))
    paths.extend(sorted((root / "project").glob("global-*-sources.json")))
    paths.append(root / "project" / "global-starter-source-ledger.json")
    return sorted({path for path in paths if path.is_file()})


def candidate_inputs(root):
    paths = sorted((root / "project").glob("global-*-candidate-ledger.json"))
    paths.extend(sorted((root / "project").glob("global-*-sources.json")))
    paths.append(root / "project" / "global-starter-source-ledger.json")
    paths.append(root / "scripts" / "source-batch.py")
    return [path for path in paths if path.is_file()]


def update_hash_index(root, database):
    db_path = str(database)
    if db_path != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    try:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS source_hashes (path TEXT PRIMARY KEY, sha256 TEXT NOT NULL, size INTEGER NOT NULL)"
        )
        previous = dict(connection.execute("SELECT path, sha256 FROM source_hashes"))
        current = {}
        changes = {"new": [], "changed": [], "unchanged": [], "removed": []}
        for path in source_inputs(root):
            relative = path.relative_to(root).as_posix()
            payload = path.read_bytes()
            digest = hashlib.sha256(payload).hexdigest()
            current[relative] = (digest, len(payload))
            old_digest = previous.get(relative)
            category = "new" if old_digest is None else ("unchanged" if old_digest == digest else "changed")
            changes[category].append(relative)
        changes["removed"] = sorted(set(previous) - set(current))
        with connection:
            for relative, (digest, size) in current.items():
                connection.execute(
                    "INSERT INTO source_hashes(path, sha256, size) VALUES (?, ?, ?) "
                    "ON CONFLICT(path) DO UPDATE SET sha256=excluded.sha256, size=excluded.size",
                    (relative, digest, size),
                )
            for relative in changes["removed"]:
                connection.execute("DELETE FROM source_hashes WHERE path = ?", (relative,))
        changes["baseline"] = "initialized" if not previous else "available"
        changes["inputCount"] = len(current)
        changes["newPaths"] = sorted(changes["new"])
        changes["changedPaths"] = sorted(changes["changed"])
        changes["unchangedPaths"] = sorted(changes["unchanged"])
        changes["removedPaths"] = changes["removed"]
        changes["_currentHashes"] = {path: digest for path, (digest, _size) in current.items()}
        changes["changedFiles"] = (changes["newPaths"] + changes["changedPaths"] + changes["removedPaths"])[:25]
        changes["unchangedCount"] = len(changes["unchanged"])
        changes["newCount"] = len(changes["new"])
        changes["changedCount"] = len(changes["changed"])
        changes["removedCount"] = len(changes["removed"])
        del changes["new"], changes["changed"], changes["unchanged"], changes["removed"]
        return changes
    finally:
        connection.close()


def candidate_work_key(record, explicit_key, roster):
    key = explicit_key or record.get("key")
    if isinstance(key, str) and re.fullmatch(r"\d{2}:\d{4}", key):
        return key
    work_id = record.get("workId")
    if isinstance(work_id, str):
        match = re.fullmatch(r"G25-(\d{2})-(\d{4})", work_id)
        if match:
            return "{}:{}".format(match.group(1), match.group(2))

    year = record.get("checkpoint", record.get("year"))
    place_id = record.get("placeId")
    cities = roster["cities"]
    states = roster["states"]
    if place_id is not None and str(place_id).zfill(2) in set(cities) | set(states):
        if year is not None:
            return "{}:{}".format(str(place_id).zfill(2), int(year))

    aliases = {}
    for place_id, name in {**cities, **states}.items():
        normalized = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        aliases[normalized] = place_id
        aliases[normalized.replace("-city", "")] = place_id
        aliases[normalized.replace("-county", "")] = place_id
    for field in ("city", "route", "place", "name"):
        value = record.get(field)
        if isinstance(value, str):
            normalized = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
            place_id = aliases.get(normalized) or aliases.get(normalized.replace("-city", ""))
            if place_id and year is not None:
                return "{}:{}".format(place_id, int(year))
    return None


def records_in_candidate_file(path, root, roster):
    if path.name == "source-batch.py":
        spec = importlib.util.spec_from_file_location("mountain_top_source_batch", path)
        if spec is None or spec.loader is None:
            raise ValueError("Could not load source batch processor")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for record in module.records():
            yield record, candidate_work_key(record, record.get("key"), roster)
        return
    payload = read_json(path)
    if isinstance(payload.get("rows"), dict):
        fields = payload.get("rowFields")
        if not isinstance(fields, list):
            raise ValueError("Candidate ledger rowFields missing: " + path.name)
        for key, values in payload["rows"].items():
            if not isinstance(values, list) or len(values) != len(fields):
                raise ValueError("Malformed candidate row in " + path.name)
            record = dict(zip(fields, values))
            yield record, candidate_work_key(record, key, roster)
        return
    for section in ("records", "held"):
        rows = payload.get(section, [])
        if not isinstance(rows, list):
            raise ValueError("Candidate section is not a list in " + path.name)
        for record in rows:
            if not isinstance(record, dict):
                raise ValueError("Candidate record is not an object in " + path.name)
            yield record, candidate_work_key(record, None, roster)


def index_candidate_records(root, database, hash_changes):
    db_path = str(database)
    connection = sqlite3.connect(db_path)
    current_paths = {
        path.relative_to(root).as_posix()
        for path in candidate_inputs(root)
    }
    removed = set(hash_changes["removedPaths"])
    try:
        connection.executescript(
            "CREATE TABLE IF NOT EXISTS candidate_evidence "
            "(record_hash TEXT PRIMARY KEY, payload_json TEXT NOT NULL, first_seen TEXT NOT NULL);"
            "CREATE TABLE IF NOT EXISTS candidate_occurrences "
            "(record_hash TEXT NOT NULL, work_key TEXT, source_path TEXT NOT NULL, occurrences INTEGER NOT NULL, "
            "PRIMARY KEY(record_hash, work_key, source_path));"
            "CREATE TABLE IF NOT EXISTS candidate_file_hashes "
            "(path TEXT PRIMARY KEY, sha256 TEXT NOT NULL);"
        )
        previous_hashes = {
            row[0] for row in connection.execute("SELECT record_hash FROM candidate_evidence")
        }
        with connection:
            for path in removed:
                connection.execute("DELETE FROM candidate_occurrences WHERE source_path = ?", (path,))
                connection.execute("DELETE FROM candidate_file_hashes WHERE path = ?", (path,))

            roster = read_json(root / "data" / "wealth-validation-queue.json")
            processed = set()
            for absolute in candidate_inputs(root):
                source_path = absolute.relative_to(root).as_posix()
                file_digest = hash_changes.get("_currentHashes", {}).get(source_path)
                if file_digest is None:
                    file_digest = hashlib.sha256(absolute.read_bytes()).hexdigest()
                if source_path == "scripts/source-batch.py":
                    dependencies = (
                        "project/global-1825-candidate-ledger.json",
                        "data/state-economic-evidence.json",
                    )
                    digest_parts = [file_digest]
                    digest_parts.extend(
                        hash_changes.get("_currentHashes", {}).get(
                            dependency,
                            hashlib.sha256((root / dependency).read_bytes()).hexdigest(),
                        )
                        for dependency in dependencies
                    )
                    file_digest = hashlib.sha256("|".join(digest_parts).encode("ascii")).hexdigest()
                old_digest = connection.execute(
                    "SELECT sha256 FROM candidate_file_hashes WHERE path = ?", (source_path,)
                ).fetchone()
                if old_digest and old_digest[0] == file_digest:
                    continue
                processed.add(source_path)
                connection.execute("DELETE FROM candidate_occurrences WHERE source_path = ?", (source_path,))
                counts = {}
                payloads = {}
                for record, work_key in records_in_candidate_file(absolute, root, roster):
                    evidence = {
                        key: value for key, value in record.items()
                        if key not in {"key", "inputHash", "status", "recordHash"}
                    }
                    serialized = json.dumps(evidence, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
                    digest = hashlib.sha256(serialized.encode("utf-8")).hexdigest()
                    occurrence_key = (digest, work_key)
                    counts[occurrence_key] = counts.get(occurrence_key, 0) + 1
                    payloads[digest] = serialized
                first_seen = datetime.now(timezone.utc).isoformat(timespec="seconds")
                for (digest, work_key), occurrences in counts.items():
                    connection.execute(
                        "INSERT OR IGNORE INTO candidate_evidence(record_hash, payload_json, first_seen) "
                        "VALUES (?, ?, ?)",
                        (digest, payloads[digest], first_seen),
                    )
                    connection.execute(
                        "INSERT INTO candidate_occurrences(record_hash, work_key, source_path, occurrences) "
                        "VALUES (?, ?, ?, ?) ON CONFLICT(record_hash, work_key, source_path) "
                        "DO UPDATE SET occurrences=excluded.occurrences",
                        (digest, work_key, source_path, occurrences),
                    )
                connection.execute(
                    "INSERT INTO candidate_file_hashes(path, sha256) VALUES (?, ?) "
                    "ON CONFLICT(path) DO UPDATE SET sha256=excluded.sha256",
                    (source_path, file_digest),
                )

        rows = connection.execute(
            "SELECT record_hash, work_key, source_path, occurrences FROM candidate_occurrences"
        ).fetchall()
        hashes = {row[0] for row in rows}
        total_occurrences = sum(row[3] for row in rows)
        task_evidence = {}
        source_paths = {}
        for digest, work_key, source_path, occurrences in rows:
            if work_key:
                task_evidence.setdefault(work_key, set()).add(digest)
            source_paths.setdefault(digest, set()).add(source_path)
        variants = [len(evidence) for evidence in task_evidence.values() if len(evidence) > 1]
        indexed_before = connection.execute("SELECT COUNT(*) FROM candidate_evidence").fetchone()[0]
        current_hashes = hashes
        evidence_rows = connection.execute(
            "SELECT record_hash, payload_json FROM candidate_evidence ORDER BY record_hash"
        ).fetchall()
        current_index = [
            {
                "recordHash": digest,
                "workKeys": sorted({row[1] for row in rows if row[0] == digest and row[1]}),
                "sourcePaths": sorted(source_paths.get(digest, set())),
                "record": json.loads(serialized),
            }
            for digest, serialized in evidence_rows
            if digest in current_hashes
        ]
        return {
            "rawCandidateRows": total_occurrences,
            "uniqueEvidenceRecords": len(current_hashes),
            "exactDuplicateCopies": total_occurrences - len(current_hashes),
            "distinctEvidenceVariantsPreserved": sum(count - 1 for count in variants),
            "workKeysWithMultipleEvidenceRecords": len(variants),
            "newUniqueRecordHashes": len(current_hashes - previous_hashes),
            "unchangedUniqueRecordHashes": len(current_hashes & previous_hashes),
            "indexedEvidenceHistoryRecords": indexed_before,
            "processedCandidateFiles": len(processed),
            "skippedUnchangedCandidateFiles": len(current_paths - processed),
            "deduplication": "Identical record hashes are stored once with every source/work-key reference; distinct hashes for one work key are retained.",
            "_index": current_index,
        }
    finally:
        connection.close()


def build_backlog(root):
    registry = read_json(root / "data" / "wealth-validation-queue.json")
    global_queue = read_json(root / "project" / "global-cities-queue.json")
    if registry["cities"] != global_queue["cities"]:
        raise ValueError("City roster differs between the canonical registry and assignment queue")
    years = registry["years"]
    if years != [1475 + 25 * index for index in range(23)]:
        raise ValueError("The canonical timeline must contain 23 checkpoints from 1475 through 2025")
    cities = registry["cities"]
    states = registry["states"]
    if len(cities) != 25 or len(states) != 50:
        raise ValueError("Expected 25 city routes and 50 state routes")

    expected = {(place_id, year) for place_id in list(cities) + list(states) for year in years}
    work = {}
    for row in registry["slots"]:
        if len(row) != 4:
            raise ValueError("Each canonical backlog slot must have place, scope, year, and status")
        place_id, scope, year, status = row
        key = (place_id, int(year))
        expected_scope = "city" if place_id in cities else "state" if place_id in states else None
        if expected_scope is None or scope != expected_scope or key not in expected:
            raise ValueError("Backlog slot is outside the canonical registry: {}".format(row))
        if key in work:
            raise ValueError("Duplicate production work key: {}:{}".format(*key))
        work[key] = {
            "workKey": "{}:{}".format(*key),
            "placeId": place_id,
            "scope": scope,
            "place": cities.get(place_id, states.get(place_id)),
            "year": int(year),
            "status": status,
        }
    if set(work) != expected:
        raise ValueError("Canonical backlog does not cover every registered place/checkpoint")
    return registry, work


def matrix_inventory(root, registry):
    years = registry["years"]
    names = dict(registry["cities"])
    names.update(registry["states"])
    city_ids = set(registry["cities"])
    lines = (root / "project" / "ATLAS_MATRIX.md").read_text(encoding="utf-8").splitlines()
    header = next((line for line in lines if line.startswith("|ID|Route or area|")), None)
    if header is None:
        raise ValueError("Atlas matrix header is missing")
    header_cells = header.strip("|").split("|")
    if [int(value) for value in header_cells[4:]] != years:
        raise ValueError("Atlas matrix years differ from the canonical registry")

    rows = {}
    for line in lines:
        if not re.match(r"^\|\d{2}\|", line):
            continue
        cells = line.strip("|").split("|")
        if len(cells) != 4 + len(years):
            raise ValueError("Atlas matrix row has an unexpected number of columns")
        place_id, place, source_count, image_count = cells[:4]
        if place_id not in names or place_id in rows or place != names[place_id]:
            raise ValueError("Atlas matrix has an unknown, duplicate, or mislabeled place: " + place_id)
        marks = cells[4:]
        if any(mark not in ("I", "S", "·") for mark in marks):
            raise ValueError("Atlas matrix contains an unknown inventory marker")
        actual_sources = sum(mark != "·" for mark in marks)
        actual_images = sum(mark == "I" for mark in marks)
        if int(source_count) != actual_sources or int(image_count) != actual_images:
            raise ValueError("Atlas matrix row totals do not match its markers for " + place_id)
        rows[place_id] = {
            "scope": "city" if place_id in city_ids else "state",
            "sourcePositions": actual_sources,
            "imagePositions": actual_images,
        }
    if set(rows) != set(names):
        raise ValueError("Atlas matrix does not contain every registered place")
    result = {}
    for scope in ("city", "state"):
        scoped = [row for row in rows.values() if row["scope"] == scope]
        planned = len(scoped) * len(years)
        sources = sum(row["sourcePositions"] for row in scoped)
        images = sum(row["imagePositions"] for row in scoped)
        result[scope] = {
            "plannedPositions": planned,
            "listedSourcePositions": sources,
            "positionsWithoutListedSources": planned - sources,
            "packagedImagePositions": images,
            "positionsWithoutPackagedImages": planned - images,
        }
    return result


def build_report(root, database):
    registry, work = build_backlog(root)
    inventory = matrix_inventory(root, registry)
    baseline = read_json(root / "data" / "us-opportunities-state-baseline.json")
    source_checked = sum(1 for row in baseline["states"] if row.get("status") == "source-checked")
    hashes = update_hash_index(root, database)
    candidates = index_candidate_records(root, database, hashes)
    candidate_index = candidates.pop("_index")
    city = inventory["city"]
    state = inventory["state"]
    return {
        "schemaVersion": 1,
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "revision": os.environ.get("GITHUB_SHA") or current_revision(root),
        "backlog": {
            "sourceOfTruth": "data/wealth-validation-queue.json",
            "assignmentMetadata": "project/global-cities-queue.json",
            "uniquePlaceCheckpointKeys": len(work),
            "duplicateKeys": 0,
            "plannedHouseholdPerspectives": len(work) * 3,
            "householdPerspectivesPerKey": 3,
        },
        "coverage": {
            "internationalExhibits": {
                "routes": 25,
                "checkpointsPerRoute": 23,
                "plannedStops": city["plannedPositions"],
                "positionsWithListedSources": city["listedSourcePositions"],
                "positionsWithoutListedSources": city["positionsWithoutListedSources"],
                "positionsWithPackagedImages": city["packagedImagePositions"],
                "positionsWithoutPackagedImages": city["positionsWithoutPackagedImages"],
                "hostedPrivatePreview": "intentionally not included in public CI reports",
            },
            "states": {
                "states": 50,
                "plannedPositions": state["plannedPositions"],
                "positionsWithListedSources": state["listedSourcePositions"],
                "positionsWithoutListedSources": state["positionsWithoutListedSources"],
                "positionsWithPackagedImages": state["packagedImagePositions"],
                "positionsWithoutPackagedImages": state["positionsWithoutPackagedImages"],
            },
            "households": {
                "plannedProfiles": len(work) * 3,
                "verifiedProfiles": None,
                "reasonUncounted": "No normalized per-profile acceptance registry; do not infer household evidence from aggregate statistics or source markers.",
            },
        },
        "sourceVerification": {
            "statesMarkedSourceChecked": source_checked,
            "stateBaselineTotal": len(baseline["states"]),
            "checkedInAsOf": baseline.get("asOf"),
            "meaning": "Dataset label only; this run does not independently verify sources.",
        },
        "historicalAcceptance": {
            "acceptedCount": None,
            "reasonUncounted": "Independent historical and editorial acceptance remains a human review gate and is not represented by the inventory matrix.",
        },
        "inputHashChanges": {
            "baseline": hashes["baseline"],
            "inputCount": hashes["inputCount"],
            "newCount": hashes["newCount"],
            "changedCount": hashes["changedCount"],
            "unchangedCount": hashes["unchangedCount"],
            "removedCount": hashes["removedCount"],
            "changedFiles": hashes["changedFiles"],
        },
        "candidateEvidence": candidates,
        "browserRegression": {"status": "reported by the parallel browser job"},
        "publicDataRefresh": {"status": "not requested for this event"},
        "remainingBlockers": BLOCKERS,
    }


def current_revision(root):
    try:
        return subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def finalize_report(base_json, validation, browser, refresh, refresh_details="", refresh_job_result="unknown"):
    report = json.loads(base_json) if base_json else {
        "schemaVersion": 1,
        "coverage": None,
        "remainingBlockers": ["Coverage report unavailable because the validation job did not produce it."],
    }
    try:
        refresh_result = json.loads(refresh_details) if refresh_details else {"status": refresh}
    except json.JSONDecodeError:
        refresh_result = {"status": refresh, "detail": refresh_details}
    if not refresh_details and refresh == "skipped":
        refresh_result = {"status": "not requested", "jobStatus": "skipped"}
    else:
        refresh_result.setdefault("jobStatus", refresh_job_result)
    browser_result = {
        "status": browser,
        "test": "scripts/test-opportunity.py",
        "widths": [390, 1440, 1920],
        "stateSelections": 50,
    }
    report["browserRegression"] = browser_result
    report["publicDataRefresh"] = refresh_result
    report["automationResults"] = {
        "validation": validation,
        "browserRegression": browser_result,
        "publicDataRefresh": refresh_result,
    }
    return report


def render_summary(report):
    coverage = report.get("coverage") or {}
    city = coverage.get("internationalExhibits", {})
    states = coverage.get("states", {})
    households = coverage.get("households", {})
    hashes = report.get("inputHashChanges", {})
    results = report.get("automationResults", {})
    refresh = results.get("publicDataRefresh", {})
    source_results = refresh.get("results", [])
    updated_sources = sum(1 for item in source_results if item.get("status") == "updated")
    unchanged_sources = sum(1 for item in source_results if item.get("status") == "unchanged")
    refresh_detail = "{} ({} updated, {} unchanged)".format(
        refresh.get("status", "not requested"), updated_sources, unchanged_sources
    )
    lines = [
        "## Mountain Top production report",
        "",
        "| Area | Current evidence |",
        "| --- | --- |",
        "| International atlas | {}/{} positions have listed sources; {}/{} have packaged images. Inventory only, not accepted exhibits. |".format(
            city.get("positionsWithListedSources", "unknown"),
            city.get("plannedStops", "unknown"),
            city.get("positionsWithPackagedImages", "unknown"),
            city.get("plannedStops", "unknown"),
        ),
        "| State evidence | {}/{} positions have listed sources; {}/{} have packaged images. |".format(
            states.get("positionsWithListedSources", "unknown"),
            states.get("plannedPositions", "unknown"),
            states.get("positionsWithPackagedImages", "unknown"),
            states.get("plannedPositions", "unknown"),
        ),
        "| Household evidence | {} planned; verified coverage not countable from current records. |".format(
            households.get("plannedProfiles", "unknown")
        ),
        "| Source verification | {} state rows are labeled source-checked; no independent verification is claimed by this run. |".format(
            report.get("sourceVerification", {}).get("statesMarkedSourceChecked", "unknown")
        ),
        "| Candidate evidence | {} distinct records retained across {} repeated work keys; {} exact copies deduplicated. |".format(
            report.get("candidateEvidence", {}).get("uniqueEvidenceRecords", "unknown"),
            report.get("candidateEvidence", {}).get("workKeysWithMultipleEvidenceRecords", "unknown"),
            report.get("candidateEvidence", {}).get("exactDuplicateCopies", "unknown"),
        ),
        "| Historical acceptance | Not machine-countable; independent human review remains required. |",
        "| Browser regression | {} at {} px; 50 state selections. |".format(
            results.get("browserRegression", {}).get("status", "not reported"),
            "/".join(str(width) for width in results.get("browserRegression", {}).get("widths", [])) or "not run",
        ),
        "| Public refresh | {}; workflow job {}. |".format(
            refresh_detail, refresh.get("jobStatus", "not reported")
        ),
        "| Changes since prior run | {} new, {} changed, {} unchanged input hashes; baseline {}. |".format(
            hashes.get("newCount", "unknown"),
            hashes.get("changedCount", "unknown"),
            hashes.get("unchangedCount", "unknown"),
            hashes.get("baseline", "unavailable"),
        ),
        "| Changed input files | {} |".format(
            ", ".join(hashes.get("changedFiles", [])) or "none detected"
        ),
        "",
        "**Remaining blockers**",
    ]
    for blocker in report.get("remainingBlockers", []):
        lines.append("- " + blocker)
    lines.extend(["", "Machine-readable report:", "", "```json", json.dumps(report, separators=(",", ":"), sort_keys=True), "```", ""])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    default_state_dir = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".cache")) / "MountainTop"
    parser.add_argument("--db", default=os.environ.get("MOUNTAIN_TOP_STATE_DB", str(default_state_dir / "pipeline.sqlite3")))
    parser.add_argument("--json-output", type=Path)
    parser.add_argument("--backlog-output", type=Path)
    parser.add_argument("--candidate-index-output", type=Path)
    parser.add_argument("--finalize", action="store_true")
    parser.add_argument("--validation-result", default=os.environ.get("VALIDATION_RESULT", "unknown"))
    parser.add_argument("--browser-result", default=os.environ.get("BROWSER_RESULT", "unknown"))
    parser.add_argument("--refresh-result", default=os.environ.get("REFRESH_RESULT", "not requested"))
    parser.add_argument("--refresh-details", default=os.environ.get("REFRESH_DETAILS", ""))
    parser.add_argument("--refresh-job-result", default=os.environ.get("REFRESH_JOB_RESULT", "unknown"))
    args = parser.parse_args()

    if args.finalize:
        report = finalize_report(
            os.environ.get("DASHBOARD_JSON", ""),
            args.validation_result,
            args.browser_result,
            args.refresh_result,
            args.refresh_details,
            args.refresh_job_result,
        )
        rendered = render_summary(report)
        if args.json_output:
            args.json_output.parent.mkdir(parents=True, exist_ok=True)
            args.json_output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary_path:
            with open(summary_path, "a", encoding="utf-8") as summary:
                summary.write(rendered)
        else:
            print(rendered)
        return

    report = build_report(args.root.resolve(), args.db)
    if args.json_output:
        args.json_output.parent.mkdir(parents=True, exist_ok=True)
        args.json_output.write_text(json.dumps(report, separators=(",", ":"), sort_keys=True), encoding="utf-8")
    if args.candidate_index_output:
        connection = sqlite3.connect(str(args.db))
        try:
            entries = []
            for digest, work_key, source_path, occurrences in connection.execute(
                "SELECT record_hash, work_key, source_path, occurrences FROM candidate_occurrences "
                "ORDER BY work_key, record_hash, source_path"
            ):
                if not any(item["recordHash"] == digest for item in entries):
                    payload = connection.execute(
                        "SELECT payload_json FROM candidate_evidence WHERE record_hash = ?", (digest,)
                    ).fetchone()[0]
                    entries.append({"recordHash": digest, "workKeys": [], "sourcePaths": [], "record": json.loads(payload)})
                entry = next(item for item in entries if item["recordHash"] == digest)
                if work_key and work_key not in entry["workKeys"]:
                    entry["workKeys"].append(work_key)
                if source_path not in entry["sourcePaths"]:
                    entry["sourcePaths"].append(source_path)
                entry["occurrences"] = entry.get("occurrences", 0) + occurrences
            args.candidate_index_output.parent.mkdir(parents=True, exist_ok=True)
            args.candidate_index_output.write_text(
                json.dumps({"schemaVersion": 1, "records": entries}, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
        finally:
            connection.close()
    if args.backlog_output:
        registry, work = build_backlog(args.root.resolve())
        payload = {
            "schemaVersion": 1,
            "sourceOfTruth": "data/wealth-validation-queue.json",
            "deduplicationKey": "placeId:year",
            "timeline": registry["years"],
            "items": list(work.values()),
        }
        args.backlog_output.parent.mkdir(parents=True, exist_ok=True)
        args.backlog_output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, separators=(",", ":"), sort_keys=True))


if __name__ == "__main__":
    main()
