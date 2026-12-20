import io
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from mt_collect import health, jsonschema_lite, parsers, stages
from mt_collect.net import RateLimiter, Response, TransportError, read_capped
from mt_collect.pipeline import Collector
from mt_collect.registry import DEFAULT_REGISTRY, REPO_ROOT, RegistryError, load_registry, semantic_problems
from mt_collect.store import Store

T0 = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)
GEO = health.load_geography(REPO_ROOT)


def make_source(**over):
    source = {
        "id": "test-source", "title": "Test", "publisher": "Test Museum", "enabled": True, "kind": "museum-api", "format": "json",
        "access": {"url": "https://example.org/api", "allowedHosts": ["example.org"], "credentialEnv": None, "credentialParam": None,
                   "credentialHeader": None, "robots": "not-applicable-documented-api"},
        "rights": {"status": "cc0", "licenseId": "CC0-1.0", "termsUrl": "https://example.org/terms", "termsCheckedOn": "2026-12-01",
                   "storagePermitted": True, "displayMode": "link-only"},
        "limits": {"minIntervalSeconds": 1, "maxRequestsPerRun": 5, "maxAttempts": 3, "timeoutSeconds": 5, "maxBytes": 100000,
                   "backoffSeconds": 2, "circuitBreakerFailures": 2, "circuitCooldownHours": 12},
        "refresh": {"intervalHours": 24, "staleAfterHours": 48},
        "payload": {"idField": "id", "requiredFields": ["title"], "recordsPath": "data", "minRecords": 1},
        "mapping": {"title": "title", "objectUrlTemplate": "https://example.org/o/{id}", "publicDomainField": "pd",
                    "placeId": "place", "year": "year"},
        "coverage": {"places": ["06"], "years": [1825]},
    }
    source.update(over)
    return source


def registry_of(*sources):
    return {"schemaVersion": 1, "sources": list(sources), "_sha256": "r" * 64}


def body(data):
    return io.BytesIO(json.dumps(data).encode())


def ok_response(data, etag=None):
    raw = json.dumps(data).encode()
    import hashlib
    return Response(200, {"ETag": etag} if etag else {}, io.BytesIO(raw), "https://example.org/api", hashlib.sha256(raw).hexdigest(), len(raw))


class FakeTransport:
    def __init__(self, *items):
        self.items, self.calls = list(items), []

    def get(self, url, headers, timeout, max_bytes, allowed_hosts):
        self.calls.append((url, dict(headers)))
        item = self.items.pop(0) if len(self.items) > 1 else self.items[0]
        if isinstance(item, Exception):
            raise item
        item.body.seek(0) if item.body else None
        return item


class Harness:
    def __init__(self, test, source, *items, **kw):
        self.dir = tempfile.TemporaryDirectory()
        test.addCleanup(self.dir.cleanup)
        self.store = Store(self.dir.name)
        test.addCleanup(self.store.close)
        self.now = T0
        self.sleeps = []
        self.transport = FakeTransport(*items)
        self.source = source
        self.collector = Collector(registry_of(source), self.store, transport=self.transport, clock=lambda: self.now,
                                   sleep=self.sleeps.append, limiter=RateLimiter(clock=lambda: 0, sleep=lambda s: None), **kw)

    def run(self, **kw):
        return self.collector.collect(self.source["id"], **kw)


DATA = {"data": [{"id": 1, "title": "Waterworks", "pd": True, "place": "06", "year": 1825},
                 {"id": 2, "title": "Mill", "pd": False}]}


class SchemaLite(unittest.TestCase):
    def test_subset(self):
        schema = {"type": "object", "required": ["a"], "additionalProperties": False,
                  "properties": {"a": {"type": "string", "pattern": "^x"}, "d": {"type": "string", "format": "date"}}}
        self.assertEqual(jsonschema_lite.errors({"a": "xy"}, schema), [])
        self.assertTrue(jsonschema_lite.errors({"a": "y", "d": "2026-13-40", "z": 1}, schema))


class RegistryTests(unittest.TestCase):
    def test_shipped_registry_valid_and_all_disabled(self):
        registry = load_registry(DEFAULT_REGISTRY)
        self.assertFalse(any(s["enabled"] for s in registry["sources"]))

    def test_enabled_requires_checked_terms_and_verified_rights(self):
        bad = make_source(rights={"status": "unverified", "licenseId": None, "termsUrl": None, "termsCheckedOn": None,
                                  "storagePermitted": True, "displayMode": "link-only"})
        self.assertTrue(semantic_problems(bad, set()))

    def test_host_must_be_allowlisted_and_ids_unique(self):
        bad = make_source()
        bad["access"]["allowedHosts"] = ["other.org"]
        self.assertTrue(semantic_problems(bad, set()))
        seen = set()
        semantic_problems(make_source(), seen)
        self.assertTrue(semantic_problems(make_source(), seen))

    def test_media_cleared_needs_open_rights_and_storage(self):
        bad = make_source()
        bad["rights"].update(displayMode="media-cleared", storagePermitted=False)
        self.assertTrue(semantic_problems(bad, set()))

    def test_invalid_registry_rejected(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as handle:
            json.dump({"schemaVersion": 1, "sources": [{"id": "x"}]}, handle)
        self.addCleanup(Path(handle.name).unlink)
        with self.assertRaises(RegistryError):
            load_registry(handle.name)


class ParserTests(unittest.TestCase):
    def src(self, fmt, **payload):
        return make_source(format=fmt, payload={"idField": "id", **payload})

    def test_csv_pipe_json_xml(self):
        rows, cols = parsers.parse_payload(self.src("csv"), io.BytesIO(b"id,title\n1,A\n2,B\n"))
        self.assertEqual((len(rows), cols), (2, ["id", "title"]))
        rows, _ = parsers.parse_payload(self.src("pipe-delimited", delimiter="|"), io.BytesIO(b"id|v\n1|x\n"))
        self.assertEqual(rows, [{"id": "1", "v": "x"}])
        rows, _ = parsers.parse_payload(self.src("json", recordsPath="a.b"), body({"a": {"b": [{"id": 1}]}}))
        self.assertEqual(rows, [{"id": 1}])
        xml = b'<?xml version="1.0"?><r><item id="7"><title>T</title></item><item id="8"><title>U</title></item></r>'
        rows, _ = parsers.parse_payload(self.src("xml", recordTag="item"), io.BytesIO(xml))
        self.assertEqual([r["id"] for r in rows], ["7", "8"])

    def test_refusals(self):
        with self.assertRaises(parsers.PayloadError):
            parsers.parse_payload(self.src("xml", recordTag="i"), io.BytesIO(b'<!DOCTYPE x [<!ENTITY a "b">]><x><i id="1"/></x>'))
        with self.assertRaises(parsers.PayloadError):
            parsers.parse_payload(self.src("csv"), io.BytesIO(b"<html>Service unavailable</html>"))
        with self.assertRaises(parsers.PayloadError):
            parsers.parse_payload(self.src("csv"), io.BytesIO(b"id,t\n1\n"))

    def test_validation(self):
        src = self.src("json", expectedColumns=["id", "x"], minRecords=2)
        with self.assertRaises(parsers.PayloadError):
            parsers.validate_payload(src, [{"id": 1}, {"id": 2}], ["id", "y"])
        with self.assertRaises(parsers.PayloadError):
            parsers.validate_payload(self.src("json"), [{"id": 1}, {"id": 1}], None)
        with self.assertRaises(parsers.PayloadError):
            parsers.validate_payload(self.src("json", requiredFields=["t"]), [{"id": 1}], None)

    def test_normalize_url_and_item_rights(self):
        self.assertEqual(parsers.normalize_url("HTTPS://Example.org:443/a/b/?utm_source=x&b=2&a=1#frag"),
                         parsers.normalize_url("https://example.org/a/b?a=1&b=2"))
        source = make_source(rights={**make_source()["rights"], "status": "unverified", "termsCheckedOn": None}, enabled=False)
        item = parsers.normalize_record(source, {"id": 1, "title": "t", "pd": True})
        self.assertEqual(item["itemRights"]["status"], "unverified")
        item = parsers.normalize_record(make_source(), {"id": 1, "title": "t", "pd": True, "place": "6", "year": "1825"})
        self.assertEqual((item["itemRights"]["status"], item["itemRights"]["displayMode"], item["workKey"]), ("public-domain", "link-only", "06:1825"))

    def test_read_capped(self):
        with self.assertRaises(TransportError):
            read_capped(200, {}, io.BytesIO(b"x" * 100), "u", 10)


class PipelineTests(unittest.TestCase):
    def test_collect_stores_object_and_provenance(self):
        h = Harness(self, make_source(), ok_response(DATA))
        result = h.run()
        self.assertEqual((result["outcome"], result["new"], result["stored"]), ("updated", 2, True))
        row = h.store.db.execute("SELECT * FROM retrievals").fetchone()
        self.assertEqual((row["license_id"], row["rights_status"], row["registry_sha256"]), ("CC0-1.0", "cc0", "r" * 64))
        self.assertTrue(h.store.object_path(row["sha256"]).exists())
        self.assertEqual(h.store.db.execute("SELECT stage FROM records").fetchone()[0], "raw_candidate")

    def test_no_body_stored_when_storage_not_permitted(self):
        source = make_source()
        source["rights"]["storagePermitted"] = False
        h = Harness(self, source, ok_response(DATA))
        self.assertFalse(h.run()["stored"])
        self.assertEqual([p for p in h.store.objects.rglob("*") if p.is_file()], [])
        self.assertIsNotNone(h.store.db.execute("SELECT sha256 FROM retrievals").fetchone()[0])

    def test_retrievals_are_immutable(self):
        h = Harness(self, make_source(), ok_response(DATA))
        h.run()
        import sqlite3
        for sql in ("UPDATE retrievals SET outcome='x'", "DELETE FROM retrievals", "DELETE FROM stage_ledger"):
            with self.assertRaises(sqlite3.IntegrityError):
                h.store.db.execute(sql)

    def test_cache_interval_then_incremental_unchanged(self):
        h = Harness(self, make_source(), ok_response(DATA))
        h.run()
        self.assertEqual(h.run()["outcome"], "skipped-cache-fresh")
        h.now += timedelta(hours=25)
        again = h.run()
        self.assertEqual((again["outcome"], again["unchanged"], again["new"]), ("unchanged", 2, 0))
        self.assertEqual(h.store.db.execute("SELECT count(*) FROM records").fetchone()[0], 2)

    def test_conditional_get_and_304(self):
        h = Harness(self, make_source(), ok_response(DATA, etag='"v1"'), Response(304, {}, None, "u", None, 0))
        h.run()
        h.now += timedelta(hours=25)
        self.assertEqual(h.run()["outcome"], "not-modified")
        self.assertEqual(h.transport.calls[1][1]["If-None-Match"], '"v1"')

    def test_changed_record_demotes_reviewed_stage_and_keeps_history(self):
        h = Harness(self, make_source(), ok_response(DATA))
        h.run()
        key = "test-source:1"
        stages.promote(h.store, key, "verified_research", "ana", "human", "note")
        changed = {"data": [{"id": 1, "title": "Waterworks (renamed)", "pd": True, "place": "06", "year": 1825}, DATA["data"][1]]}
        h.transport.items = [ok_response(changed)]
        h.now += timedelta(hours=25)
        self.assertEqual(h.run()["changed"], 1)
        self.assertEqual(h.store.db.execute("SELECT stage FROM records WHERE record_key=?", (key,)).fetchone()[0], "raw_candidate")
        self.assertEqual(h.store.db.execute("SELECT count(*) FROM record_versions WHERE record_key=?", (key,)).fetchone()[0], 2)

    def test_retry_limit_backoff_and_retry_after(self):
        err = TransportError("HTTP 429", outcome="http-429", http_status=429, retry_after=7, retryable=True)
        h = Harness(self, make_source(), err)
        result = h.run()
        self.assertEqual(result["outcome"], "http-429")
        self.assertEqual(len(h.transport.calls), 3)
        self.assertEqual(h.sleeps, [7, 7])

    def test_non_retryable_stops_immediately_and_circuit_opens(self):
        h = Harness(self, make_source(), TransportError("HTTP 404", outcome="http-404", http_status=404))
        h.run(); h.run(force=True)
        self.assertEqual(len(h.transport.calls), 2)
        self.assertEqual(h.run(force=True)["outcome"], "skipped-circuit-open")
        h.now += timedelta(hours=13)
        self.assertEqual(h.run(force=True)["outcome"], "http-404")

    def test_rate_limit_spacing(self):
        clock = [0.0]
        slept = []
        limiter = RateLimiter(clock=lambda: clock[0], sleep=lambda s: (slept.append(s), clock.__setitem__(0, clock[0] + s)))
        limiter.wait("a", 2); clock[0] += 0.5; limiter.wait("a", 2); limiter.wait("b", 2)
        self.assertEqual(slept, [1.5])

    def test_invalid_payload_is_failure_and_nothing_ingested(self):
        h = Harness(self, make_source(), ok_response({"data": [{"id": 1}]}))
        self.assertEqual(h.run()["outcome"], "invalid-payload")
        self.assertEqual(h.store.db.execute("SELECT count(*) FROM records").fetchone()[0], 0)

    def test_policy_gates(self):
        self.assertEqual(Harness(self, make_source(enabled=False), ok_response(DATA)).run()["outcome"], "skipped-disabled")
        bulk = make_source(kind="bulk-download")
        h = Harness(self, bulk, ok_response(DATA))
        self.assertEqual(h.run()["outcome"], "skipped-bulk-not-authorised")
        self.assertEqual(h.transport.calls, [])
        cred = make_source()
        cred["access"].update(credentialEnv="MT_TEST_KEY", credentialHeader="X-Api-Key")
        h = Harness(self, cred, ok_response(DATA), environ={})
        self.assertEqual(h.run()["outcome"], "skipped-credential-missing")
        self.assertEqual(h.transport.calls, [])
        h = Harness(self, cred, ok_response(DATA), environ={"MT_TEST_KEY": "secret"})
        h.run()
        self.assertEqual(h.transport.calls[0][1]["X-Api-Key"], "secret")
        self.assertNotIn("secret", json.dumps([dict(r) for r in h.store.db.execute("SELECT * FROM retrievals")]))

    def test_robots_respected_and_fails_closed(self):
        src = make_source()
        src["access"]["robots"] = "respect"
        h = Harness(self, src, ok_response(DATA), robots_fetch=lambda url: "User-agent: *\nDisallow: /")
        self.assertEqual(h.run()["outcome"], "robots-denied")
        self.assertEqual(h.transport.calls, [])
        def boom(url): raise OSError("down")
        h = Harness(self, src, ok_response(DATA), robots_fetch=boom)
        self.assertEqual(h.run()["outcome"], "robots-denied")
        h = Harness(self, src, ok_response(DATA), robots_fetch=lambda url: "User-agent: *\nDisallow: /private")
        self.assertEqual(h.run()["outcome"], "updated")

    def test_duplicates_across_sources_detected(self):
        a, b = make_source(id="source-a"), make_source(id="source-b")
        h = Harness(self, a, ok_response(DATA))
        h.collector.registry["sources"].append(b)
        h.collector.collect("source-a")
        h.collector.collect("source-b")
        groups = h.store.duplicate_groups()
        self.assertEqual(len(groups), 2)
        self.assertEqual(groups[0]["recordKeys"], ["source-a:1", "source-b:1"])


class StageTests(unittest.TestCase):
    def setUp(self):
        self.h = Harness(self, make_source(), ok_response(DATA))
        self.h.run()
        self.store, self.key = self.h.store, "test-source:1"

    def test_sequential_and_role_rules(self):
        p = lambda stage, actor, kind, **kw: stages.promote(self.store, self.key, stage, actor, kind, "receipt", **kw)
        with self.assertRaises(stages.PromotionError):
            p("creative_review", "ana", "human")
        with self.assertRaises(stages.PromotionError):
            p("verified_research", "bot", "script")
        p("verified_research", "ana", "human")
        p("creative_review", "ben", "ai")
        with self.assertRaises(stages.PromotionError):
            p("independent_approval", "ana", "human")
        with self.assertRaises(stages.PromotionError):
            p("independent_approval", "carl", "ai")
        p("independent_approval", "carl", "human")
        with self.assertRaises(stages.PromotionError):
            p("deployment", "dee", "human")
        p("deployment", "dee", "human", human_approval_ref="issue#1 comment")
        ledger = self.store.db.execute("SELECT count(*) FROM stage_ledger WHERE record_key=?", (self.key,)).fetchone()[0]
        self.assertEqual(ledger, 5)

    def test_verified_research_needs_work_key_and_receipt(self):
        with self.assertRaises(stages.PromotionError):
            stages.promote(self.store, "test-source:2", "verified_research", "ana", "human", "r")
        with self.assertRaises(stages.PromotionError):
            stages.promote(self.store, self.key, "verified_research", "ana", "human", " ")


class HealthTests(unittest.TestCase):
    def test_health_and_coverage(self):
        source = make_source()
        h = Harness(self, source, ok_response(DATA))
        h.run()
        later = T0 + timedelta(hours=100)
        report = health.build_health(registry_of(source, make_source(id="off-source", enabled=False)), h.store, GEO, now=later)
        s = report["sources"][0]
        self.assertEqual((s["accessibility"], s["stale"]["source"], s["stale"]["records"], s["records"]), ("ok", True, 2, 2))
        self.assertEqual(report["sources"][1]["accessibility"], "disabled")
        cities = report["summary"]["coverage"]["cities"]
        self.assertEqual((cities["checkpoints"], cities["withRecords"]), (575, 1))
        self.assertEqual(report["summary"]["coverage"]["states"]["checkpoints"], 1150)
        page = health.render_html(report)
        self.assertIn("Philadelphia", page)
        self.assertNotIn("http://", page.replace("https://json-schema", ""))

    def test_failures_counted(self):
        h = Harness(self, make_source(), TransportError("HTTP 503", outcome="http-503", http_status=503, retryable=True))
        h.run()
        s = health.source_health(h.source, h.store, T0)
        self.assertEqual((s["failedConnections"]["last30Days"], s["consecutiveFailures"]), (1, 1))
        self.assertEqual(s["accessibility"], "failing")


if __name__ == "__main__":
    unittest.main()
