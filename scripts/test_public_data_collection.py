import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from check_public_data_storage import check_directory
from refresh_public_sources import (
    RefreshError,
    collect,
    load_manifest,
    parse_payload,
    refresh_one,
    render_summary,
)


SOURCE = {
    "id": "test-table",
    "title": "Test table",
    "publisher": "U.S. Census Bureau",
    "dataset": "test dataset",
    "table": "T1",
    "sourceUrl": "https://data.census.gov/table/T1",
    "license": "Not independently verified; review source-specific terms.",
    "url": "https://www2.census.gov/test.dat",
    "format": "pipe-delimited",
    "expectedColumns": ["GEO_ID", "VALUE", "MOE"],
    "minimumRows": 3,
    "population": "Test population.",
    "limitations": "Aggregate only.",
}
BODY = b"GEO_ID|VALUE|MOE\n01000|10|1\n02000|20|2\n"


class FakeResponse:
    def __init__(self, url, body, headers=None):
        self.url = url
        self.body = body
        self.headers = headers or {}

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def geturl(self):
        return self.url

    def read(self, _limit):
        return self.body


class FakeOpener:
    def __init__(self, responses):
        self.responses = list(responses)
        self.requests = []

    def open(self, request, timeout):
        self.requests.append((request, timeout))
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


class PublicCollectionTests(unittest.TestCase):
    def test_checked_in_manifest_is_allowlisted_and_has_provenance(self):
        manifest_path = Path(__file__).resolve().parents[1] / "data" / "public-refresh-manifest.json"
        manifest = load_manifest(manifest_path)
        self.assertEqual(len(manifest["sources"]), 3)
        self.assertTrue(all(source["publisher"] == "U.S. Census Bureau" for source in manifest["sources"]))

    def test_manifest_rejects_non_allowlisted_urls(self):
        with tempfile.TemporaryDirectory() as temp:
            manifest = {"schemaVersion": 1, "sources": [dict(SOURCE, url="https://example.com/data")]}
            path = Path(temp) / "manifest.json"
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(RefreshError, "allowlist"):
                load_manifest(path)

    def test_manifest_requires_https_source_citation(self):
        with tempfile.TemporaryDirectory() as temp:
            manifest = {
                "schemaVersion": 1,
                "sources": [dict(SOURCE, sourceUrl="http://data.census.gov/table/T1")],
            }
            path = Path(temp) / "manifest.json"
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(RefreshError, "citation URL must use HTTPS"):
                load_manifest(path)

    def test_record_hashes_deduplicate_exact_copies_and_keep_distinct_rows(self):
        body = b"GEO_ID|VALUE|MOE\n01000|10|1\n01000|10|1\n02000|20|2\n"
        info, records = parse_payload(SOURCE, body)
        self.assertEqual(info["records"], 2)
        self.assertEqual(info["exactDuplicateCopies"], 1)
        self.assertEqual(len({record["recordHash"] for record in records}), 2)
        self.assertEqual(records[0]["sourceUrl"], SOURCE["sourceUrl"])
        self.assertEqual(records[0]["downloadUrl"], SOURCE["url"])
        self.assertEqual(records[0]["license"], SOURCE["license"])
        self.assertEqual(records[0]["reviewStatus"], "unreviewed")
        self.assertEqual(records[0]["values"]["GEO_ID"], "01000")

    def test_conflicting_duplicate_geoid_fails_without_losing_either_version(self):
        body = b"GEO_ID|VALUE|MOE\n01000|10|1\n01000|11|1\n"
        with self.assertRaisesRegex(RefreshError, "conflicting duplicate GEO_ID"):
            parse_payload(SOURCE, body)

    def test_conditional_refresh_reuses_cached_body_and_reports_unchanged(self):
        with tempfile.TemporaryDirectory() as temp:
            cache_dir = Path(temp)
            first_opener = FakeOpener([
                FakeResponse(SOURCE["url"], BODY, {"ETag": '"v1"'})
            ])
            with patch("refresh_public_sources.urllib.request.build_opener", return_value=first_opener):
                first = refresh_one(SOURCE, cache_dir)
            self.assertEqual(first["status"], "updated")
            records_path = cache_dir / "test-table.records.jsonl"
            self.assertTrue(records_path.exists())
            first_record_bytes = records_path.read_bytes()

            not_modified = urllib.error.HTTPError(
                SOURCE["url"], 304, "Not Modified", {"ETag": '"v1"'}, io.BytesIO()
            )
            second_opener = FakeOpener([not_modified])
            with patch(
                "refresh_public_sources.parse_payload",
                side_effect=AssertionError("unchanged records should be reused"),
            ):
                with patch("refresh_public_sources.urllib.request.build_opener", return_value=second_opener):
                    second = refresh_one(SOURCE, cache_dir)
            self.assertEqual(second["status"], "unchanged")
            self.assertEqual(second["processing"], "cached")
            self.assertEqual(second["recordsFile"], "test-table.records.jsonl")
            self.assertEqual(second_opener.requests[0][0].get_header("If-none-match"), '"v1"')
            self.assertEqual(second["sha256"], first["sha256"])
            self.assertEqual(records_path.read_bytes(), first_record_bytes)

    def test_source_metadata_change_reprocesses_cached_records(self):
        with tempfile.TemporaryDirectory() as temp:
            cache_dir = Path(temp)
            first_opener = FakeOpener([
                FakeResponse(SOURCE["url"], BODY, {"ETag": '"v1"'})
            ])
            with patch("refresh_public_sources.urllib.request.build_opener", return_value=first_opener):
                refresh_one(SOURCE, cache_dir)

            updated_source = dict(SOURCE, limitations="Updated limitation.")
            not_modified = urllib.error.HTTPError(
                SOURCE["url"], 304, "Not Modified", {"ETag": '"v1"'}, io.BytesIO()
            )
            second_opener = FakeOpener([not_modified])
            with patch("refresh_public_sources.urllib.request.build_opener", return_value=second_opener):
                result = refresh_one(updated_source, cache_dir)
            records = (cache_dir / "test-table.records.jsonl").read_text(encoding="utf-8")
            self.assertEqual(result["processing"], "parsed")
            self.assertIn("Updated limitation.", records)

    def test_record_schema_change_reprocesses_cached_records(self):
        with tempfile.TemporaryDirectory() as temp:
            cache_dir = Path(temp)
            first_opener = FakeOpener([
                FakeResponse(SOURCE["url"], BODY, {"ETag": '"v1"'})
            ])
            with patch("refresh_public_sources.urllib.request.build_opener", return_value=first_opener):
                refresh_one(SOURCE, cache_dir)

            not_modified = urllib.error.HTTPError(
                SOURCE["url"], 304, "Not Modified", {"ETag": '"v1"'}, io.BytesIO()
            )
            second_opener = FakeOpener([not_modified])
            with patch("refresh_public_sources.RECORD_SCHEMA_VERSION", 3):
                with patch("refresh_public_sources.urllib.request.build_opener", return_value=second_opener):
                    result = refresh_one(SOURCE, cache_dir)
            records = (cache_dir / "test-table.records.jsonl").read_text(encoding="utf-8")
            self.assertEqual(result["processing"], "parsed")
            self.assertIn('"schemaVersion":3', records)

    def test_transient_fetch_is_retried_with_bounded_timeout(self):
        with tempfile.TemporaryDirectory() as temp:
            opener = FakeOpener([
                urllib.error.URLError("temporary failure"),
                FakeResponse(SOURCE["url"], BODY),
            ])
            with patch("refresh_public_sources.urllib.request.build_opener", return_value=opener):
                with patch("refresh_public_sources.time.sleep"):
                    result = refresh_one(SOURCE, Path(temp))
            self.assertEqual(result["status"], "updated")
            self.assertEqual(len(opener.requests), 2)
            self.assertTrue(all(timeout == 15 for _request, timeout in opener.requests))

    def test_candidate_storage_cap_fails_without_silently_truncating_data(self):
        with tempfile.TemporaryDirectory() as temp:
            cache_dir = Path(temp)
            (cache_dir / "candidate.payload").write_bytes(b"oversized")
            with patch("refresh_public_sources.refresh_one", return_value={
                "id": SOURCE["id"],
                "status": "updated",
                "records": 1,
                "exactDuplicateCopies": 0,
            }):
                with patch("refresh_public_sources.MAX_ARTIFACT_BYTES", 1):
                    report = collect({"sources": [SOURCE]}, cache_dir)
            self.assertEqual(report["status"], "failed")
            self.assertEqual(report["candidateBytes"], 9)
            self.assertEqual(report["errors"][0]["id"], "storage-bound")

    def test_artifact_storage_gate_counts_report_and_candidate_files(self):
        with tempfile.TemporaryDirectory() as temp:
            cache_dir = Path(temp)
            (cache_dir / "candidate.payload").write_bytes(b"12345678")
            with patch("check_public_data_storage.MAX_ARTIFACT_BYTES", 8):
                self.assertEqual(check_directory(cache_dir), 8)
                (cache_dir / "collection-report.json").write_bytes(b"9")
                with self.assertRaisesRegex(ValueError, "per-run limit"):
                    check_directory(cache_dir)

    def test_collection_summary_keeps_processing_records_and_hash_columns_aligned(self):
        report = {
            "status": "success",
            "successfulSources": 1,
            "sourceCount": 1,
            "recordCount": 5,
            "exactDuplicateCopies": 0,
            "candidateBytes": 100,
            "candidateByteLimit": 200,
            "sources": [{
                "id": "test-table",
                "status": "unchanged",
                "processing": "cached",
                "records": 5,
                "sha256": "abc123",
            }],
            "errors": [],
        }
        summary = render_summary(report)
        self.assertIn("| test-table | unchanged | cached | 5 | `abc123` |", summary)


if __name__ == "__main__":
    unittest.main()
