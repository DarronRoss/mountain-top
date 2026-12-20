import json
import tempfile
import unittest
from pathlib import Path

from checkpoint_dashboard import build_dashboard, read_deployment_ledger, read_matrix_cells


class CheckpointDashboardTests(unittest.TestCase):
    def test_dashboard_covers_all_registered_city_and_state_positions(self):
        root = Path(__file__).resolve().parents[1]
        report = build_dashboard(root, "pass", "pass")
        self.assertEqual(report["summary"]["total"], 1725)
        self.assertEqual(report["summary"]["city"]["planned"], 575)
        self.assertEqual(report["summary"]["state"]["planned"], 1150)
        self.assertEqual(len({row["key"] for row in report["checkpoints"]}), 1725)
        self.assertEqual(report["summary"]["city"]["deployment"]["viewablePrivate"], 319)
        self.assertEqual(report["summary"]["state"]["deployment"]["notTracked"], 1150)
        self.assertEqual(report["summary"]["automatedTesting"]["dashboardIntegrity"], "passed")
        self.assertEqual(report["deploymentLedger"]["sourceListedNotDeployed"], 7)
        self.assertEqual(report["deploymentLedger"]["deployedWithoutListedSource"], 0)
        self.assertEqual(len(report["gapQueues"]["cityDeployment"]), 256)
        self.assertEqual(len(report["gapQueues"]["checkpointTesting"]), 1725)
        self.assertEqual(
            len(report["gapQueues"]["sourceResearch"]),
            report["summary"]["researchGapKeys"],
        )
        self.assertEqual(report["summary"]["gapQueueCounts"]["cityDeployment"], 256)
        self.assertEqual(report["summary"]["gapQueueCounts"]["stateDeploymentNotTracked"], 1150)
        self.assertEqual(report["summary"]["gapQueueCounts"]["heldEvidence"], 1)

    def test_source_imagery_review_and_deployment_are_independent(self):
        root = Path(__file__).resolve().parents[1]
        report = build_dashboard(root)
        by_key = {row["key"]: row for row in report["checkpoints"]}
        philly = by_key["06:2025"]
        self.assertEqual(philly["historicalValidation"]["status"], "pass")
        self.assertEqual(philly["implementation"]["status"], "integration-receipt")
        self.assertEqual(philly["deployment"], "viewable-private")
        self.assertEqual(philly["imagery"], "source-only")
        self.assertEqual(by_key["26:2025"]["deployment"], "not-tracked-for-state-checkpoints")
        self.assertEqual(by_key["26:2025"]["testing"], "not-tracked-per-checkpoint")
        self.assertEqual(by_key["25:1850"]["candidateEvidence"], "held")
        self.assertIn("25:1850", report["gapQueues"]["heldEvidence"])
        self.assertNotIn("25:1850", report["gapQueues"]["sourceResearch"])
        self.assertNotIn("25:1850", report["gapQueues"]["candidateReview"])

    def test_ledger_rejects_non_city_checkpoint(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "project").mkdir()
            (root / "project" / "global-preview-coverage.json").write_text(
                json.dumps({"baseline": {"viewableKeys": ["26:2025"]}, "batches": []}),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "non-city or unknown"):
                read_deployment_ledger(root, {"01"}, [2025])

    def test_matrix_requires_every_place_and_year_marker(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "project").mkdir()
            registry = {
                "years": [1475],
                "cities": {"01": "City"},
                "states": {"26": "State"},
            }
            (root / "project" / "ATLAS_MATRIX.md").write_text(
                "|ID|Route or area|Sources at stops|Images at stops|1475|\n"
                "|--|--|--:|--:|--|\n"
                "|01|City|0|0|·|\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "does not cover all"):
                read_matrix_cells(root, registry)


if __name__ == "__main__":
    unittest.main()
