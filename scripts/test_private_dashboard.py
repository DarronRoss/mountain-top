import unittest

from private_dashboard import build_view_model, render_html


def fixture_report():
    checkpoints = []
    cities = {str(index).zfill(2): "City {}".format(index) for index in range(1, 26)}
    states = {str(index): "State {}".format(index) for index in range(26, 76)}
    years = [1475 + 25 * index for index in range(23)]
    for place_id, place in {**cities, **states}.items():
        scope = "city" if place_id in cities else "state"
        for year in years:
            city_pass = place_id == "01" and year == 1475
            deployed = place_id == "01" and year == 1475
            checkpoints.append(
                {
                    "key": "{}:{}".format(place_id, year),
                    "placeId": place_id,
                    "place": place,
                    "scope": scope,
                    "year": year,
                    "sourceAvailability": "listed" if year == 1475 else "missing",
                    "imagery": "packaged" if year == 1475 else "no-source",
                    "historicalValidation": {
                        "status": "pass" if city_pass else "not-reviewed",
                        "receipt": "project/handoffs/example-Q.md" if city_pass else None,
                    },
                    "implementation": {
                        "status": "integration-receipt" if city_pass else "not-tracked",
                        "receipt": None,
                    },
                    "testing": "not-tracked-per-checkpoint",
                    "deployment": (
                        "viewable-private" if deployed else "not-viewable-private"
                    )
                    if scope == "city"
                    else "not-tracked-for-state-checkpoints",
                    "candidateEvidence": "none-indexed",
                }
            )
    return {
        "checkpoints": checkpoints,
        "summary": {
            "total": 1725,
            "city": {
                "planned": 575,
                "deployment": {"viewablePrivate": 1},
                "historicalValidation": {"pass": 1},
                "sourceAvailability": {"listed": 1},
            },
            "state": {
                "planned": 1150,
                "deployment": {"viewablePrivate": 0},
                "historicalValidation": {"pass": 0},
                "sourceAvailability": {"listed": 1},
            },
            "researchGapKeys": 1,
            "candidateKeysAwaitingReview": 0,
            "heldEvidenceKeys": 0,
        },
        "deploymentLedger": {},
        "gapQueues": {
            "sourceResearch": ["26:1500"],
            "cityDeployment": [],
            "candidateReview": [],
            "heldEvidence": [],
            "imagery": [],
            "historicalValidation": [],
            "implementation": [],
            "checkpointTesting": [],
        },
        "statusDefinitions": {
            "historicalValidation": "Only exact Q receipts count; escape <untrusted> content."
        },
    }


class PrivateDashboardTests(unittest.TestCase):
    def test_all_places_and_separate_city_completion_percentages(self):
        model = build_view_model(fixture_report())
        self.assertEqual(model["scopeCounts"]["city"], {"places": 25, "checkpoints": 575})
        self.assertEqual(model["scopeCounts"]["state"], {"places": 50, "checkpoints": 1150})
        self.assertEqual(model["gapQueues"]["stateSourceResearch"], ["26:1500"])
        self.assertEqual(model["gapQueues"]["citySourceResearch"], [])
        first_city = next(place for place in model["places"] if place["placeId"] == "01")
        self.assertEqual(first_city["percentages"]["sources"], round(100 / 23, 1))
        self.assertEqual(first_city["percentages"]["historicalQ"], round(100 / 23, 1))
        self.assertEqual(first_city["percentages"]["privateDeployment"], round(100 / 23, 1))
        self.assertEqual(first_city["percentages"]["testingTracked"], 0)
        self.assertEqual(first_city["rightsClearance"], "not-tracked")
        michigan = next(place for place in model["places"] if place["placeId"] == "44")
        self.assertEqual(michigan["planned"], 23)
        self.assertEqual(michigan["privateDeployment"], 0)

    def test_html_is_offline_and_includes_scope_controls_and_approval_notes(self):
        html = render_html(build_view_model(fixture_report()))
        self.assertIn("25 cities · 575 checkpoints", html)
        self.assertIn("50 states · 1,150 checkpoints", html)
        self.assertIn("Independent Q review", html)
        self.assertIn("rights clearance", html)
        self.assertIn('data-scope="state"', html)
        self.assertNotIn("<script src=", html)
        self.assertNotIn("<link rel=\"stylesheet\" href=", html)
        self.assertIn("\\u003c", html)


if __name__ == "__main__":
    unittest.main()
