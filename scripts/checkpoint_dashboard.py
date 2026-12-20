"""Build a deterministic, checkpoint-level view of evidence and delivery status."""

import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

from production_report import (
    build_backlog,
    candidate_inputs,
    candidate_work_key,
    index_candidate_records,
    matrix_inventory,
    read_json,
    records_in_candidate_file,
    update_hash_index,
)


MARKERS = {"I", "S", "·"}
RECEIPT_NAME = re.compile(r"G25-(\d{2})-(\d{4})-([QI])\.md$")
VERDICT = re.compile(r"^Verdict:\s*(PASS|BLOCKED|FAIL)\b", re.IGNORECASE | re.MULTILINE)


def read_matrix_cells(root, registry):
    years = registry["years"]
    names = {**registry["cities"], **registry["states"]}
    path = root / "project" / "ATLAS_MATRIX.md"
    lines = path.read_text(encoding="utf-8").splitlines()
    header = next((line for line in lines if line.startswith("|ID|Route or area|")), None)
    if header is None:
        raise ValueError("Atlas matrix header is missing")
    if [int(value) for value in header.strip("|").split("|")[4:]] != years:
        raise ValueError("Atlas matrix timeline differs from the canonical registry")

    cells_by_place = {}
    for line in lines:
        if not re.match(r"^\|\d{2}\|", line):
            continue
        columns = line.strip("|").split("|")
        place_id, place = columns[:2]
        marks = columns[4:]
        if place_id not in names or place_id in cells_by_place or place != names[place_id]:
            raise ValueError("Atlas matrix has an unknown, duplicate, or mislabeled place: " + place_id)
        if len(marks) != len(years) or any(mark not in MARKERS for mark in marks):
            raise ValueError("Atlas matrix contains invalid checkpoint markers for " + place_id)
        cells_by_place[place_id] = dict(zip(years, marks))
    if set(cells_by_place) != set(names):
        raise ValueError("Atlas matrix does not cover all registered places")
    return cells_by_place


def read_deployment_ledger(root, city_ids, years):
    path = root / "project" / "global-preview-coverage.json"
    ledger = json.loads(path.read_text(encoding="utf-8"))
    keys = list(ledger.get("baseline", {}).get("viewableKeys", []))
    latest_version = ledger.get("baseline", {}).get("version")
    deployed_commit = ledger.get("baseline", {}).get("commit")
    for batch in ledger.get("batches", []):
        keys.extend(batch.get("viewableKeys", []))
        if latest_version is None or batch.get("version", 0) > latest_version:
            latest_version = batch.get("version")
            deployed_commit = batch.get("commit")

    allowed = {
        "{}:{}".format(place_id, year)
        for place_id in city_ids
        for year in years
    }
    if any(key not in allowed for key in keys):
        raise ValueError("Deployment ledger contains a non-city or unknown checkpoint")
    return set(keys), latest_version, deployed_commit


def read_role_receipts(root):
    receipts = {}
    handoff_dir = root / "project" / "handoffs"
    if not handoff_dir.exists():
        return receipts
    for path in handoff_dir.glob("G25-*.md"):
        match = RECEIPT_NAME.fullmatch(path.name)
        if not match:
            continue
        city_id, year, role = match.groups()
        key = "{}:{}".format(city_id, year)
        receipt = {"path": path.relative_to(root).as_posix()}
        if role == "Q":
            verdict = VERDICT.search(path.read_text(encoding="utf-8"))
            receipt["verdict"] = verdict.group(1).upper() if verdict else "UNCLASSIFIED"
        receipts[(key, role)] = receipt
    return receipts


def index_candidates(root):
    with tempfile.TemporaryDirectory(prefix="mountain-top-dashboard-") as temp_dir:
        database = Path(temp_dir) / "pipeline.sqlite3"
        changes = update_hash_index(root, database)
        result = index_candidate_records(root, database, changes)
    roster = read_json(root / "data" / "wealth-validation-queue.json")
    active_keys = set()
    held_keys = set()
    for path in candidate_inputs(root):
        if path.name == "source-batch.py":
            for record, key in records_in_candidate_file(path, root, roster):
                if key:
                    active_keys.add(key)
            continue
        payload = read_json(path)
        if isinstance(payload.get("rows"), dict):
            fields = payload.get("rowFields")
            for key, values in payload["rows"].items():
                record = dict(zip(fields, values))
                work_key = candidate_work_key(record, key, roster)
                if work_key:
                    active_keys.add(work_key)
            continue
        for section in ("records", "held"):
            for record in payload.get(section, []):
                work_key = candidate_work_key(record, None, roster)
                if work_key:
                    (held_keys if section == "held" else active_keys).add(work_key)
    return result, active_keys, held_keys


def build_dashboard(root, contract_test_status="not-run", browser_test_status="not-run"):
    registry, work = build_backlog(root)
    inventory = matrix_inventory(root, registry)
    matrix_cells = read_matrix_cells(root, registry)
    city_ids = set(registry["cities"])
    deployed_keys, ledger_version, ledger_commit = read_deployment_ledger(
        root, city_ids, registry["years"]
    )
    receipts = read_role_receipts(root)
    candidates, candidate_keys, held_keys = index_candidates(root)
    source_listed_city_keys = {
        "{}:{}".format(place_id, year)
        for place_id in city_ids
        for year in registry["years"]
        if matrix_cells[place_id][year] != "·"
    }

    checkpoints = []
    for (place_id, year), slot in work.items():
        key = slot["workKey"]
        mark = matrix_cells[place_id][year]
        q_receipt = receipts.get((key, "Q"))
        i_receipt = receipts.get((key, "I"))
        if q_receipt is None:
            validation_status = "not-reviewed"
        elif q_receipt["verdict"] == "PASS":
            validation_status = "pass"
        elif q_receipt["verdict"] in ("BLOCKED", "FAIL"):
            validation_status = q_receipt["verdict"].lower()
        else:
            validation_status = "receipt-unclassified"

        checkpoints.append({
            "key": key,
            "placeId": place_id,
            "place": slot["place"],
            "scope": slot["scope"],
            "year": year,
            "sourceAvailability": "listed" if mark != "·" else "missing",
            "imagery": "packaged" if mark == "I" else "source-only" if mark == "S" else "no-source",
            "historicalValidation": {
                "status": validation_status,
                "receipt": q_receipt["path"] if q_receipt else None,
            },
            "implementation": {
                "status": "integration-receipt" if i_receipt else "not-tracked",
                "receipt": i_receipt["path"] if i_receipt else None,
            },
            "testing": "not-tracked-per-checkpoint",
            "deployment": (
                "viewable-private" if key in deployed_keys else "not-viewable-private"
            ) if slot["scope"] == "city" else "not-tracked-for-state-checkpoints",
            "candidateEvidence": "present" if key in candidate_keys else "held" if key in held_keys else "none-indexed",
        })

    if len(checkpoints) != 1725 or len({item["key"] for item in checkpoints}) != 1725:
        raise ValueError("Dashboard must contain exactly 1,725 unique checkpoints")

    summary = {}
    for scope in ("city", "state"):
        rows = [item for item in checkpoints if item["scope"] == scope]
        q_counts = {}
        for row in rows:
            status = row["historicalValidation"]["status"]
            q_counts[status] = q_counts.get(status, 0) + 1
        summary[scope] = {
            "planned": len(rows),
            "sourceAvailability": {
                "listed": sum(row["sourceAvailability"] == "listed" for row in rows),
                "missing": sum(row["sourceAvailability"] == "missing" for row in rows),
            },
            "imagery": {
                "packaged": sum(row["imagery"] == "packaged" for row in rows),
                "sourceOnly": sum(row["imagery"] == "source-only" for row in rows),
                "noSource": sum(row["imagery"] == "no-source" for row in rows),
            },
            "historicalValidation": q_counts,
            "implementationReceipts": sum(
                row["implementation"]["status"] == "integration-receipt" for row in rows
            ),
            "testing": {
                "perCheckpointTracked": 0,
                "perCheckpointNotTracked": len(rows),
            },
            "deployment": {
                "viewablePrivate": sum(row["deployment"] == "viewable-private" for row in rows),
                "notViewablePrivate": sum(row["deployment"] == "not-viewable-private" for row in rows),
                "notTracked": sum(row["deployment"] == "not-tracked-for-state-checkpoints" for row in rows),
            },
        }

    research_gaps = [
        row["key"] for row in checkpoints
        if row["sourceAvailability"] == "missing" and row["candidateEvidence"] == "none-indexed"
    ]
    candidate_review = [
        row["key"] for row in checkpoints
        if row["candidateEvidence"] == "present"
        and row["historicalValidation"]["status"] in ("not-reviewed", "receipt-unclassified", "blocked", "fail")
    ]
    held_evidence = [
        row["key"] for row in checkpoints if row["candidateEvidence"] == "held"
    ]
    image_gaps = [
        row["key"] for row in checkpoints
        if row["sourceAvailability"] == "listed" and row["imagery"] != "packaged"
    ]
    historical_review_gaps = [
        row["key"] for row in checkpoints
        if row["historicalValidation"]["status"] != "pass"
    ]
    implementation_gaps = [
        row["key"] for row in checkpoints
        if row["implementation"]["status"] != "integration-receipt"
    ]
    city_deployment_gaps = [
        row["key"] for row in checkpoints
        if row["scope"] == "city" and row["deployment"] != "viewable-private"
    ]
    return {
        "schemaVersion": 1,
        "sourceOfTruth": {
            "checkpoints": "data/wealth-validation-queue.json",
            "sourceAndImagery": "project/ATLAS_MATRIX.md",
            "cityDeployment": "project/global-preview-coverage.json",
            "reviewAndImplementation": "project/handoffs/G25-*-{Q,I}.md",
        },
        "deploymentLedger": {
            "latestVersion": ledger_version,
            "applicationCommit": ledger_commit,
            "cityKeysTracked": len(deployed_keys),
            "sourceListedCityKeys": len(source_listed_city_keys),
            "sourceListedNotDeployed": len(source_listed_city_keys - deployed_keys),
            "deployedWithoutListedSource": len(deployed_keys - source_listed_city_keys),
            "stateDeploymentTracking": "not present in the city deployment ledger",
        },
        "summary": {
            "total": len(checkpoints),
            "city": summary["city"],
            "state": summary["state"],
            "candidateEvidence": {
                "rawRows": candidates["rawCandidateRows"],
                "uniqueRecords": candidates["uniqueEvidenceRecords"],
                "exactDuplicateCopies": candidates["exactDuplicateCopies"],
                "duplicateBacklogKeys": 0,
                "keysWithMultipleDistinctEvidenceRecords": candidates["workKeysWithMultipleEvidenceRecords"],
            },
            "automatedTesting": {
                "checkpointSpecificCoverage": "not tracked",
                "contractSuite": {
                    "status": contract_test_status,
                    "evidenceReference": "not supplied",
                },
                "browserSuite": {
                    "status": browser_test_status,
                    "evidenceReference": "not supplied",
                },
                "dashboardIntegrity": "passed",
            },
            "researchGapKeys": len(research_gaps),
            "candidateKeysAwaitingReview": len(candidate_review),
            "heldEvidenceKeys": len(held_evidence),
            "gapQueueCounts": {
                "sourceResearch": len(research_gaps),
                "candidateReview": len(candidate_review),
                "heldEvidence": len(held_evidence),
                "sourceListedWithoutPackagedImage": len(image_gaps),
                "historicalValidation": len(historical_review_gaps),
                "implementation": len(implementation_gaps),
                "checkpointTesting": len(checkpoints),
                "cityDeployment": len(city_deployment_gaps),
                "stateDeploymentNotTracked": summary["state"]["planned"],
            },
        },
        "researchGaps": {
            "missingSourceWithoutIndexedCandidate": research_gaps,
            "existingCandidateNeedsReview": candidate_review,
        },
        "gapQueues": {
            "priorityOrder": [
                "candidate-backed source claims needing independent review",
                "existing R receipts ready for Creative and Q",
                "source-missing checkpoints without existing candidate evidence",
                "source-listed checkpoints without packaged imagery",
                "unintegrated checkpoints after independent review",
                "unverified city deployment keys",
            ],
            "sourceResearch": research_gaps,
            "candidateReview": candidate_review,
            "heldEvidence": held_evidence,
            "imagery": image_gaps,
            "historicalValidation": historical_review_gaps,
            "implementation": implementation_gaps,
            "checkpointTesting": [row["key"] for row in checkpoints],
            "cityDeployment": city_deployment_gaps,
            "stateDeployment": {
                "status": "not tracked by the city deployment ledger",
                "count": summary["state"]["planned"],
            },
        },
        "statusDefinitions": {
            "sourceAvailability": "Listed means an Atlas source marker exists; it is not source verification.",
            "imagery": "Packaged, source-only, or no-source follows Atlas I/S/dot markers; no rights clearance is inferred.",
            "historicalValidation": "Only an exact G25 Q receipt is counted; PASS is scoped to that receipt.",
            "implementation": "Only an exact G25 I receipt is counted; deployed status is separate.",
            "testing": "Existing automated tests cover contracts and UI flows, not individual historical checkpoints.",
            "deployment": "Only the owner-private city deployment ledger is tracked; state keys remain untracked.",
        },
        "checkpoints": checkpoints,
    }


def render_markdown(report):
    tests = report["summary"]["automatedTesting"]
    lines = [
        "# Mountain Top checkpoint dashboard",
        "",
        "Generated from the checked-in QA registries. Source presence, imagery, historical review, implementation, automated testing, and deployment are separate measures.",
        "",
        "Latest city deployment ledger: v{} · {} viewable city checkpoints. State deployment is not tracked by this ledger.".format(
            report["deploymentLedger"]["latestVersion"],
            report["deploymentLedger"]["cityKeysTracked"],
        ),
        "",
        "| Scope | Planned | Sources listed | Packaged images | Source-only | Q PASS | Q blocked/fail | I receipts | Tests by checkpoint | Deployed |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|---:|",
    ]
    for scope in ("city", "state"):
        row = report["summary"][scope]
        validation = row["historicalValidation"]
        blocked = validation.get("blocked", 0) + validation.get("fail", 0)
        deployed = row["deployment"]["viewablePrivate"]
        lines.append(
            "| {} | {} | {} | {} | {} | {} | {} | {} | {}/{} tracked | {} |".format(
                scope.title(),
                row["planned"],
                row["sourceAvailability"]["listed"],
                row["imagery"]["packaged"],
                row["imagery"]["sourceOnly"],
                validation.get("pass", 0),
                blocked,
                row["implementationReceipts"],
                row["testing"]["perCheckpointTracked"],
                row["planned"],
                deployed if scope == "city" else "not tracked",
            )
        )
    lines.extend([
        "",
        "Contract suite: {} ({}) · browser suite: {} ({}). These are aggregate results, not per-checkpoint test coverage.".format(
            tests["contractSuite"]["status"],
            tests["contractSuite"]["evidenceReference"],
            tests["browserSuite"]["status"],
            tests["browserSuite"]["evidenceReference"],
        ),
    ])
    evidence = report["summary"]["candidateEvidence"]
    lines.extend([
        "",
        "## Duplicate and backlog checks",
        "",
        "- Canonical duplicate checkpoint keys: {}.".format(evidence["duplicateBacklogKeys"]),
        "- Candidate rows: {} raw, {} unique; {} exact repeated copies deduplicated.".format(
            evidence["rawRows"], evidence["uniqueRecords"], evidence["exactDuplicateCopies"]
        ),
        "- Work keys with multiple distinct evidence records: {}.".format(
            evidence["keysWithMultipleDistinctEvidenceRecords"]
        ),
        "- Source-missing keys with no indexed candidate: {}.".format(
            report["summary"]["researchGapKeys"]
        ),
        "- Candidate keys awaiting independent review: {}.".format(
            report["summary"]["candidateKeysAwaitingReview"]
        ),
        "- Held candidate keys kept out of new research assignments: {}.".format(
            report["summary"]["heldEvidenceKeys"]
        ),
        "- Remaining queue sizes: {} source-research, {} source-listed imagery, {} historical-review, {} implementation, {} city-deployment; state deployment remains untracked.".format(
            report["summary"]["gapQueueCounts"]["sourceResearch"],
            report["summary"]["gapQueueCounts"]["sourceListedWithoutPackagedImage"],
            report["summary"]["gapQueueCounts"]["historicalValidation"],
            report["summary"]["gapQueueCounts"]["implementation"],
            report["summary"]["gapQueueCounts"]["cityDeployment"],
        ),
        "",
        "## Highest-value next work",
        "",
        "1. Reuse existing candidate ledgers and complete independent Q review of staged 1825 evidence; do not repeat archival discovery for those keys.",
        "2. Advance the existing Philadelphia, New York City, and New Orleans 1750 research receipts through Creative and independent review.",
        "3. Prioritize the 765 state checkpoints without listed sources and all 1,150 state checkpoints without packaged imagery; follow packets 18 and 22 and start with the existing Michigan pilot.",
        "4. For city research, select only unclaimed missing-source keys from `researchGaps.missingSourceWithoutIndexedCandidate`; candidate-backed keys route to review, not duplicate research.",
        "",
        "Testing is reported separately from historical validation. Aggregate browser/contract passes do not certify individual checkpoint content. State deployment, per-checkpoint QA, source verification, and rights clearance remain untracked or human-gated.",
        "",
        "The JSON output contains one row for each of the 575 city and 1,150 state checkpoints.",
        "",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--json-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--contract-test-status", choices=("pass", "fail", "not-run"), default="not-run")
    parser.add_argument("--browser-test-status", choices=("pass", "fail", "not-run"), default="not-run")
    parser.add_argument("--contract-test-reference", default="not supplied")
    parser.add_argument("--browser-test-reference", default="not supplied")
    args = parser.parse_args()

    report = build_dashboard(args.root.resolve(), args.contract_test_status, args.browser_test_status)
    report["summary"]["automatedTesting"]["contractSuite"]["evidenceReference"] = args.contract_test_reference
    report["summary"]["automatedTesting"]["browserSuite"]["evidenceReference"] = args.browser_test_reference
    args.json_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.json_output.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    args.markdown_output.write_text(render_markdown(report), encoding="utf-8")
    print("PASS: {} unique checkpoint rows ({} city, {} state); dashboard written.".format(
        report["summary"]["total"],
        report["summary"]["city"]["planned"],
        report["summary"]["state"]["planned"],
    ))


if __name__ == "__main__":
    main()
