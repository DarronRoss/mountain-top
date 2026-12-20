import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from production_report import build_backlog, finalize_report, index_candidate_records, render_summary, update_hash_index
from refresh_public_sources import RefreshError, validate_payload

SOURCE_BATCH_PATH = Path(__file__).with_name("source-batch.py")
SOURCE_BATCH_SPEC = importlib.util.spec_from_file_location("mountain_top_source_batch_test", SOURCE_BATCH_PATH)
SOURCE_BATCH = importlib.util.module_from_spec(SOURCE_BATCH_SPEC)
SOURCE_BATCH_SPEC.loader.exec_module(SOURCE_BATCH)


class ProductionReportTests(unittest.TestCase):
    def test_hash_index_detects_new_unchanged_changed_and_removed_inputs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "data").mkdir()
            for path in ("data/wealth-validation-queue.json", "data/state-economic-evidence.json",
                         "data/us-opportunities-state-baseline.json", "data/us-opportunity-program-pilot.json",
                         "data/wealth-profile-anchors.json", "data/london-chapters.js", "data/evidence.js"):
                (root / path).write_text("v1", encoding="utf-8")
            (root / "project").mkdir()
            for path in ("global-cities-queue.json", "wave1-queue.json", "ATLAS_MATRIX.md",
                         "global-starter-source-ledger.json"):
                (root / "project" / path).write_text("v1", encoding="utf-8")
            db = root / "state.sqlite"
            first = update_hash_index(root, db)
            self.assertEqual(first["newCount"], 11)
            self.assertEqual(first["baseline"], "initialized")

            second = update_hash_index(root, db)
            self.assertEqual(second["unchangedCount"], 11)
            self.assertEqual(second["changedCount"], 0)

            (root / "data" / "evidence.js").write_text("v2", encoding="utf-8")
            (root / "project" / "wave1-queue.json").unlink()
            third = update_hash_index(root, db)
            self.assertEqual(third["changedCount"], 1)
            self.assertEqual(third["removedCount"], 1)

    def test_final_report_records_all_independent_job_results(self):
        report = finalize_report('{"coverage":{"internationalExhibits":{"plannedStops":575}}}',
                                 "failure", "success", "skipped")
        self.assertEqual(report["automationResults"]["validation"], "failure")
        self.assertEqual(report["automationResults"]["browserRegression"]["status"], "success")
        self.assertEqual(report["automationResults"]["publicDataRefresh"]["status"], "not requested")

    def test_final_report_keeps_source_changes_and_refresh_job_result(self):
        refresh_details = json.dumps({
            "status": "success",
            "results": [{"status": "updated"}, {"status": "unchanged"}],
        })
        report = finalize_report("{}", "success", "success", "success", refresh_details, "success")
        rendered = render_summary(report)
        self.assertEqual(report["publicDataRefresh"]["jobStatus"], "success")
        self.assertIn("1 updated, 1 unchanged", rendered)

    def test_canonical_backlog_rejects_duplicate_place_year(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "data").mkdir()
            (root / "project").mkdir()
            roster = {
                "years": [1475 + index * 25 for index in range(23)],
                "cities": {str(i).zfill(2): "City {}".format(i) for i in range(1, 26)},
                "states": {str(i).zfill(2): "State {}".format(i) for i in range(26, 76)},
                "slots": [["01", "city", 1475, "pending"], ["01", "city", 1475, "pending"]],
            }
            queue = {"cities": roster["cities"]}
            (root / "data" / "wealth-validation-queue.json").write_text(json.dumps(roster), encoding="utf-8")
            (root / "project" / "global-cities-queue.json").write_text(json.dumps(queue), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate production work key"):
                build_backlog(root)

    def test_census_rows_require_unique_state_codes_and_expected_columns(self):
        source = {
            "id": "test-source",
            "expectedColumns": ["GEO_ID", "VALUE", "MOE"],
            "format": "pipe-delimited",
            "minimumRows": 51,
        }
        rows = ["GEO_ID|VALUE|MOE"]
        rows.extend(["{:09d}|{}|{}".format(i, i, 1) for i in range(1, 57)])
        self.assertEqual(validate_payload(source, "\n".join(rows).encode("utf-8"))["records"], 56)
        rows[-1] = "000000001|56|1"
        with self.assertRaisesRegex(RefreshError, "duplicate GEO_ID"):
            validate_payload(source, "\n".join(rows).encode("utf-8"))

    def test_source_batch_hashes_records_and_emits_only_new_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "pipeline.sqlite3"
            original = {"key": "06:1825", "title": "Waterworks", "url": "https://example.org/a", "inputHash": "file-a"}
            distinct = dict(original, url="https://example.org/b", inputHash="file-b")
            rows, duplicates = SOURCE_BATCH.deduplicate_records([original, original, distinct])
            self.assertEqual(len(rows), 2)
            self.assertEqual(duplicates, 1)
            self.assertNotEqual(rows[0]["recordHash"], rows[1]["recordHash"])

            first = SOURCE_BATCH.incremental_rows(rows, db)
            second = SOURCE_BATCH.incremental_rows(rows, db)
            revised = dict(original, title="Revised source", inputHash="file-c")
            changed, _ = SOURCE_BATCH.deduplicate_records([revised])
            third = SOURCE_BATCH.incremental_rows(changed, db)
            self.assertEqual(len(first), 2)
            self.assertEqual(second, [])
            self.assertEqual(len(third), 1)

    def test_candidate_index_deduplicates_exact_copies_and_preserves_distinct_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "data").mkdir()
            (root / "project").mkdir()
            roster = {
                "cities": {str(i).zfill(2): "City {}".format(i) for i in range(1, 26)},
                "states": {str(i).zfill(2): "State {}".format(i) for i in range(26, 76)},
            }
            (root / "data" / "wealth-validation-queue.json").write_text(json.dumps(roster), encoding="utf-8")
            shared = {
                "workId": "G25-01-1475",
                "title": "Period source",
                "url": "https://example.org/one",
                "claim": "A distinct claim.",
            }
            distinct = dict(shared, url="https://example.org/two", claim="A second distinct claim.")
            (root / "project" / "global-1475-candidate-ledger.json").write_text(
                json.dumps({"records": [shared, shared, distinct]}), encoding="utf-8"
            )
            (root / "project" / "global-starter-source-ledger.json").write_text(
                json.dumps({"records": [shared]}), encoding="utf-8"
            )
            db = root / "state.sqlite"
            changes = {
                "baseline": "initialized",
                "newPaths": [
                    "project/global-1475-candidate-ledger.json",
                    "project/global-starter-source-ledger.json",
                ],
                "changedPaths": [],
                "unchangedPaths": [],
                "removedPaths": [],
            }

            first = index_candidate_records(root, db, changes)
            self.assertEqual(first["rawCandidateRows"], 4)
            self.assertEqual(first["uniqueEvidenceRecords"], 2)
            self.assertEqual(first["exactDuplicateCopies"], 2)
            self.assertEqual(first["workKeysWithMultipleEvidenceRecords"], 1)
            self.assertEqual(first["distinctEvidenceVariantsPreserved"], 1)
            self.assertEqual(first["newUniqueRecordHashes"], 2)
            one_record = next(item for item in first["_index"] if item["record"]["url"].endswith("/one"))
            self.assertEqual(len(one_record["sourcePaths"]), 2)

            unchanged = index_candidate_records(root, db, {
                "baseline": "available",
                "newPaths": [],
                "changedPaths": [],
                "unchangedPaths": [
                    "project/global-1475-candidate-ledger.json",
                    "project/global-starter-source-ledger.json",
                ],
                "removedPaths": [],
            })
            self.assertEqual(unchanged["processedCandidateFiles"], 0)
            self.assertEqual(unchanged["skippedUnchangedCandidateFiles"], 2)
            self.assertEqual(unchanged["unchangedUniqueRecordHashes"], 2)


if __name__ == "__main__":
    unittest.main()
