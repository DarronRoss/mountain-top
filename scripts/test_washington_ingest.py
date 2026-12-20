import json
import tempfile
import unittest
from pathlib import Path

from ingest_washington import (
    ingest_packages,
    normalize_url,
    validate_instance,
)


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "research" / "washington-import.schema.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def source(url):
    return {
        "title": "Institutional record",
        "institution": "Example Archive",
        "url": url,
        "locator": "Catalog record 123",
        "actualDate": "1800",
        "checkedOn": "2026-12-20",
    }


def dedup(url, existing_match="none", duplicate_of=None):
    return {
        "canonicalSourceId": "example:123",
        "normalizedUrl": normalize_url(url),
        "existingMatch": existing_match,
        "duplicateOf": duplicate_of or [],
    }


def blank_package(template_only=False):
    return {
        "$schema": "./washington-import.schema.json",
        "schemaVersion": 1,
        "templateOnly": template_only,
        "generatedFromCommit": "2790416ae1b2e2eedc373433231bd4df7d3d6b1b",
        "records": {
            "historicalCandidates": [],
            "stateMetrics": [],
            "opportunityPrograms": [],
        },
    }


def state_metric(value, url):
    return {
        "stateFips": "26",
        "state": "Michigan",
        "metric": "Median gross rent",
        "value": value,
        "unit": "USD per month",
        "denominator": "Renter-occupied units paying cash rent",
        "observationPeriod": "2025 ACS 1-year",
        "boundaryVintage": "2020 Census state boundary",
        "source": source(url),
        "method": "Reported estimate.",
        "uncertainty": "See source table.",
        "limitations": "Median is not a current rental listing.",
        "deduplication": dedup(url),
        "reviewStatus": "unreviewed",
    }


class WashingtonIngestionTests(unittest.TestCase):
    def test_checked_in_template_passes_schema_and_empty_batch_guard(self):
        template = json.loads(
            (ROOT / "research" / "washington-import-template.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(validate_instance(template, SCHEMA), [])
        self.assertNotIn("allOf", SCHEMA["properties"])
        self.assertIn("allOf", SCHEMA)

    def test_schema_rejects_nonempty_template_only_package(self):
        package = blank_package(template_only=True)
        package["records"]["historicalCandidates"].append({})
        errors = validate_instance(package, SCHEMA)
        self.assertTrue(any("maxItems" in error for error in errors))

    def test_reconciles_city_state_and_program_records_without_side_effects(self):
        package = blank_package()
        historical_url = "https://example.org/archive/charleston-1800"
        package["records"]["historicalCandidates"].append(
            {
                "workKey": "08:1800",
                "placeId": "08",
                "place": "Charleston",
                "checkpoint": 1800,
                "geography": "Charleston, South Carolina",
                "source": source(historical_url),
                "claim": "A bounded institutional claim.",
                "limits": "Not a household survey.",
                "topic": "home",
                "dateStatus": "period",
                "rights": {
                    "status": "unverified",
                    "itemSpecificUrl": historical_url,
                    "credit": "Example Archive",
                    "displayMode": "link-only",
                },
                "deduplication": dedup(historical_url),
                "reviewStatus": "unreviewed",
            }
        )
        state_history_url = "https://example.org/archive/michigan-1775"
        package["records"]["historicalCandidates"].append(
            {
                "workKey": "44:1775",
                "placeId": "44",
                "place": "Michigan",
                "checkpoint": 1775,
                "geography": "Anishinaabe lands, later part of Michigan",
                "source": source(state_history_url),
                "claim": "A historically bounded source claim.",
                "limits": "Not a statewide household sample.",
                "topic": "rights",
                "dateStatus": "context",
                "rights": {
                    "status": "unverified",
                    "itemSpecificUrl": state_history_url,
                    "credit": "Example Archive",
                    "displayMode": "link-only",
                },
                "deduplication": dedup(state_history_url),
                "reviewStatus": "unreviewed",
            }
        )
        metric_url = "https://example.org/michigan/table"
        package["records"]["stateMetrics"].append(
            {
                "stateFips": "26",
                "state": "Michigan",
                "metric": "Local wealth percentile",
                "value": None,
                "unit": "percentile",
                "denominator": "Michigan households",
                "observationPeriod": "2024",
                "boundaryVintage": "2020 Census state boundary",
                "source": source(metric_url),
                "method": "Not estimated.",
                "uncertainty": "Unavailable.",
                "limitations": "National data do not establish this state cutoff.",
                "missingReason": "No state-specific cutoff published in the checked source.",
                "deduplication": dedup(metric_url),
                "reviewStatus": "unreviewed",
            }
        )
        program_url = "https://example.org/program"
        package["records"]["opportunityPrograms"].append(
            {
                "id": "test-program-1",
                "title": "Example program",
                "operator": "Example operator",
                "category": "training",
                "path": "Ask the official operator.",
                "scope": {
                    "kind": "state",
                    "stateFips": ["26"],
                    "coverageLabel": "Michigan",
                    "placeFips": [],
                    "countyFips": [],
                },
                "readiness": "Confirm current rules.",
                "checkedOn": "2026-12-20",
                "officialUrl": program_url,
                "guard": "Listing is not an award or eligibility decision.",
                "sources": [{"label": "Official operator", "url": program_url}],
                "deduplication": dedup(program_url),
                "reviewStatus": "unreviewed",
            }
        )
        self.assertEqual(validate_instance(package, SCHEMA), [])
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "washington-batch.json"
            path.write_text(json.dumps(package), encoding="utf-8")
            report = ingest_packages(ROOT, SCHEMA_PATH, [path])
        self.assertEqual(report["status"], "ready-for-independent-review")
        self.assertEqual(report["recordsStagedForIndependentReview"], 4)
        self.assertEqual(report["checkpointReconciliation"]["historicalCandidates"], 2)
        self.assertEqual(report["checkpointReconciliation"]["stateMetrics"], 1)
        self.assertEqual(report["checkpointReconciliation"]["opportunityPrograms"], 1)
        self.assertEqual(report["imageryRights"]["linkOnly"], 2)
        self.assertEqual(report["imageryRights"]["unverified"], 2)
        self.assertEqual(len(report["missingData"]), 1)
        state_candidate = next(
            item
            for item in report["sourceProvenance"]
            if item["workKey"] == "44:1775"
        )
        self.assertEqual(state_candidate["checkpointScope"], "state")
        self.assertEqual(state_candidate["checkpointSourceInventoryStatus"], "missing")
        self.assertIn("packageSha256", report["sourceProvenance"][0])

    def test_existing_checkpoint_source_duplicate_is_reported_and_excluded(self):
        package = blank_package()
        url = "https://www.loc.gov/item/98690000"
        package["records"]["historicalCandidates"].append(
            {
                "workKey": "06:1750",
                "placeId": "06",
                "place": "Philadelphia",
                "checkpoint": 1750,
                "geography": "Philadelphia and surrounding area",
                "source": source(url),
                "claim": "Existing candidate claim.",
                "limits": "Existing candidate limits.",
                "topic": "home",
                "dateStatus": "context",
                "rights": {
                    "status": "unverified",
                    "itemSpecificUrl": url,
                    "credit": "Library of Congress",
                    "displayMode": "link-only",
                },
                "deduplication": dedup(
                    url,
                    "checked",
                    [
                        "sha256:9e8c83d98ccccc455a989951b48690bd20bedf5a962f1a18cba48def0d997cba"
                    ],
                ),
                "reviewStatus": "unreviewed",
            }
        )
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "duplicate.json"
            path.write_text(json.dumps(package), encoding="utf-8")
            report = ingest_packages(ROOT, SCHEMA_PATH, [path])
        self.assertEqual(report["status"], "ready-for-independent-review")
        self.assertEqual(report["duplicateRecordCount"], 1)
        self.assertEqual(report["recordsStagedForIndependentReview"], 0)
        self.assertEqual(
            report["duplicateFindings"][0]["disposition"],
            "excluded-from-normalized-output",
        )

    def test_city_id_and_checkpoint_must_match_canonical_roster(self):
        package = blank_package()
        url = "https://example.org/candidate"
        package["records"]["historicalCandidates"].append(
            {
                "workKey": "08:1800",
                "placeId": "09",
                "place": "Charleston",
                "checkpoint": 1800,
                "geography": "Charleston",
                "source": source(url),
                "claim": "Claim.",
                "limits": "Limits.",
                "topic": "home",
                "dateStatus": "period",
                "rights": {
                    "status": "unverified",
                    "itemSpecificUrl": url,
                    "credit": "Example Archive",
                    "displayMode": "link-only",
                },
                "deduplication": dedup(url),
                "reviewStatus": "unreviewed",
            }
        )
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "mismatch.json"
            path.write_text(json.dumps(package), encoding="utf-8")
            report = ingest_packages(ROOT, SCHEMA_PATH, [path])
        self.assertEqual(report["status"], "blocked")
        self.assertTrue(
            any("canonical city/state roster" in error for error in report["errors"])
        )

    def test_state_metric_reconciles_to_baseline_and_blocks_conflicts(self):
        baseline = json.loads(
            (ROOT / "data" / "us-opportunities-state-baseline.json").read_text(
                encoding="utf-8"
            )
        )
        michigan = next(row for row in baseline["states"] if row["fips"] == "26")
        known_value = michigan["medianGrossRent"]["estimate"]
        package = blank_package()
        package["records"]["stateMetrics"].append(
            state_metric(known_value, "https://example.org/michigan/rent")
        )
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "matching-metric.json"
            path.write_text(json.dumps(package), encoding="utf-8")
            matching = ingest_packages(ROOT, SCHEMA_PATH, [path])
        self.assertEqual(matching["status"], "ready-for-independent-review")
        self.assertEqual(len(matching["baselineMetricMatches"]), 1)

        package["records"]["stateMetrics"][0]["value"] = known_value + 1
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "conflicting-metric.json"
            path.write_text(json.dumps(package), encoding="utf-8")
            conflicting = ingest_packages(ROOT, SCHEMA_PATH, [path])
        self.assertEqual(conflicting["status"], "blocked")
        self.assertEqual(conflicting["recordsStagedForIndependentReview"], 0)
        self.assertTrue(conflicting["metricConflicts"])

    def test_conflicting_metrics_across_packages_are_reported(self):
        packages = []
        for suffix, value in (("a", 20), ("b", 30)):
            url = "https://example.org/michigan/wealth-" + suffix
            package = blank_package()
            record = state_metric(value, url)
            record["metric"] = "Local wealth percentile"
            record["observationPeriod"] = "2024"
            record["deduplication"]["canonicalSourceId"] = "michigan:wealth:" + suffix
            package["records"]["stateMetrics"].append(record)
            packages.append((suffix, package))
        with tempfile.TemporaryDirectory() as temp:
            paths = []
            for suffix, package in packages:
                path = Path(temp) / (suffix + ".json")
                path.write_text(json.dumps(package), encoding="utf-8")
                paths.append(path)
            report = ingest_packages(ROOT, SCHEMA_PATH, paths)
        self.assertEqual(report["status"], "blocked")
        self.assertEqual(len(report["metricConflicts"]), 1)
        self.assertEqual(report["metricConflicts"][0]["packages"], ["a.json", "b.json"])


if __name__ == "__main__":
    unittest.main()
