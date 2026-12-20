import copy
import json
import tempfile
import unittest

from mt_collect import health, jsonschema_lite, washington
from mt_collect.registry import REPO_ROOT, read_json
from mt_collect.store import Store

GEO = health.load_geography(REPO_ROOT)
SCHEMA = read_json(REPO_ROOT / "research" / "washington-import.schema.json")
TEMPLATE = read_json(REPO_ROOT / "research" / "washington-import-template.json")


def candidate(url="https://example.org/objects/1", work_key="06:1825", **over):
    rec = {
        "workKey": work_key, "placeId": work_key[:2], "place": "Philadelphia", "checkpoint": int(work_key[3:]),
        "geography": "Philadelphia, Pennsylvania", "claim": "A claim.", "limits": "Not a price.", "topic": "water", "dateStatus": "range",
        "source": {"title": "Object", "institution": "Museum", "url": url, "locator": "item 1", "actualDate": "c. 1825", "checkedOn": "2026-12-20"},
        "rights": {"status": "unverified", "itemSpecificUrl": url, "credit": "Museum", "license": None, "assetUrl": None, "displayMode": "link-only"},
        "deduplication": {"canonicalSourceId": "museum:1", "normalizedUrl": url, "existingMatch": "none", "duplicateOf": []},
        "reviewStatus": "unreviewed",
    }
    rec.update(over)
    return rec


def batch(*records, template_only=False):
    out = copy.deepcopy(TEMPLATE)
    out["templateOnly"] = template_only
    out["records"]["historicalCandidates"] = list(records)
    return out


class WashingtonSchema(unittest.TestCase):
    def test_v1_template_still_valid(self):
        self.assertEqual(washington.validate_batch(TEMPLATE, GEO), {"errors": [], "warnings": []})

    def test_template_only_guard_is_now_enforced(self):
        bad = batch(candidate(), template_only=True)
        self.assertTrue(jsonschema_lite.errors(bad, SCHEMA))

    def test_non_template_batch_needs_records(self):
        self.assertTrue(jsonschema_lite.errors(batch(), SCHEMA))

    def test_v1_record_without_retrieval_block_is_valid(self):
        self.assertEqual(washington.validate_batch(batch(candidate()), GEO)["errors"], [])

    def test_optional_retrieval_block_validates_shape(self):
        good = candidate(retrieval={"sourceId": "s", "retrievalId": 1, "sha256": "a" * 64})
        self.assertEqual(jsonschema_lite.errors(batch(good), SCHEMA), [])
        bad = candidate(retrieval={"sourceId": "s", "retrievalId": 0, "sha256": "zz"})
        self.assertTrue(jsonschema_lite.errors(batch(bad), SCHEMA))


class WashingtonGate(unittest.TestCase):
    def errors(self, *records, store=None):
        return washington.validate_batch(batch(*records), GEO, store)["errors"]

    def test_held_key_refused(self):
        self.assertTrue(any("held" in e for e in self.errors(candidate(work_key="25:1850"))))

    def test_key_consistency(self):
        self.assertTrue(any("placeId" in e for e in self.errors(candidate(placeId="07"))))
        self.assertTrue(any("checkpoint" in e for e in self.errors(candidate(checkpoint=1850))))
        self.assertTrue(any("23 checkpoints" in e for e in self.errors(candidate(work_key="06:1826", checkpoint=1826))))

    def test_batch_duplicates(self):
        second = candidate()
        self.assertTrue(any("duplicates" in e for e in self.errors(candidate(), second)))
        other = candidate(url="https://example.org/objects/1?utm_source=x")
        other["deduplication"]["canonicalSourceId"] = "museum:2"
        self.assertTrue(any("same normalized URL" in e for e in self.errors(candidate(), other)))

    def test_existing_queue_match_must_be_declared(self):
        queue = read_json(washington.QUEUE_PATH)
        url = queue["items"][0]["sourceEvidence"][0]["url"]
        errs = self.errors(candidate(url=url, work_key="07:1825"))
        self.assertTrue(any("already exists" in e for e in errs))

    def test_import_is_gated_and_lands_in_raw_candidate(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        store = Store(d.name)
        self.addCleanup(store.close)
        good = batch(candidate())
        raw = json.dumps(good).encode()
        result = washington.import_batch(store, good, raw, GEO)
        self.assertEqual(result["new"], 1)
        self.assertEqual(store.db.execute("SELECT stage FROM records").fetchone()[0], "raw_candidate")
        self.assertEqual(washington.import_batch(store, good, raw, GEO)["unchanged"], 1)
        with self.assertRaises(ValueError):
            washington.import_batch(store, batch(candidate(work_key="25:1850")), b"{}", GEO)
        self.assertEqual(store.db.execute("SELECT count(*) FROM records").fetchone()[0], 1)

    def test_retrieval_reference_must_match_immutable_record(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        store = Store(d.name)
        self.addCleanup(store.close)
        with store.db:
            rid = store.add_retrieval(source_id="s", url="u", requested_at="t", outcome="updated", attempts=1, sha256="b" * 64)
        ok = candidate(retrieval={"sourceId": "s", "retrievalId": rid, "sha256": "b" * 64})
        bad = candidate(retrieval={"sourceId": "s", "retrievalId": rid, "sha256": "c" * 64})
        self.assertEqual(self.errors(ok, store=store), [])
        self.assertTrue(self.errors(bad, store=store))


if __name__ == "__main__":
    unittest.main()
