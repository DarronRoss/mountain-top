"""Refresh allowlisted public Census sources into an unreviewed, versioned cache."""

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse


ALLOWED_HOSTS = {"www2.census.gov"}
MAX_BYTES = 2 * 1024 * 1024
MAX_ARTIFACT_BYTES = 20 * 1024 * 1024
TIMEOUT_SECONDS = 15
ATTEMPTS = 2
MAX_WORKERS = 2
RECORD_SCHEMA_VERSION = 2
USER_AGENT = "MountainTop-public-source-refresh/1.0 (read-only; aggregate data)"


class RefreshError(Exception):
    pass


def allowed_https_url(url):
    parsed = urlparse(url)
    return (
        parsed.scheme == "https"
        and parsed.hostname in ALLOWED_HOSTS
        and parsed.port in (None, 443)
        and parsed.username is None
        and parsed.password is None
    )


def valid_https_reference(url):
    parsed = urlparse(url)
    return (
        parsed.scheme == "https"
        and bool(parsed.hostname)
        and parsed.port in (None, 443)
        and parsed.username is None
        and parsed.password is None
    )


class AllowlistedRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        if not allowed_https_url(new_url):
            raise RefreshError("Redirect leaves the HTTPS source allowlist")
        return super().redirect_request(request, response, code, message, headers, new_url)


def load_manifest(path):
    manifest = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or manifest.get("schemaVersion") != 1 or not isinstance(manifest.get("sources"), list):
        raise RefreshError("Unsupported public-source manifest")
    if not manifest["sources"]:
        raise RefreshError("Public-source manifest has no sources")
    source_ids = set()
    for source in manifest["sources"]:
        if not isinstance(source, dict):
            raise RefreshError("Each manifest source must be an object")
        source_id = source.get("id")
        if not isinstance(source_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", source_id):
            raise RefreshError("Source IDs must be lowercase slugs")
        if source_id in source_ids:
            raise RefreshError("Source IDs must be present and unique")
        if not allowed_https_url(source.get("url", "")):
            raise RefreshError("Source URL is not on the HTTPS allowlist: " + str(source_id))
        required_provenance = (
            "title",
            "publisher",
            "dataset",
            "table",
            "sourceUrl",
            "license",
            "population",
            "limitations",
        )
        if any(not source.get(key) for key in required_provenance):
            raise RefreshError("Source provenance is incomplete: " + str(source_id))
        if not valid_https_reference(source["sourceUrl"]):
            raise RefreshError("Source citation URL must use HTTPS: " + str(source_id))
        if source.get("format") == "pipe-delimited":
            columns = source.get("expectedColumns")
            if not isinstance(columns, list) or len(columns) < 2:
                raise RefreshError("Expected columns are missing: " + str(source_id))
            if not isinstance(source.get("minimumRows", 51), int):
                raise RefreshError("Minimum row count is invalid: " + str(source_id))
        elif source.get("format") != "pdf":
            raise RefreshError("Unsupported source format: " + str(source_id))
        source_ids.add(source_id)
    return manifest


def parse_payload(source, body):
    if source.get("format") == "pdf":
        if not body.startswith(b"%PDF-") or len(body) < 10000:
            raise RefreshError("{} is not a valid Census PDF payload".format(source["id"]))
        return {"bytes": len(body), "format": "pdf", "records": None}, []

    if source.get("format") != "pipe-delimited":
        raise RefreshError("{} has an unsupported payload format".format(source["id"]))
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError as error:
        raise RefreshError("{} is not UTF-8 table data".format(source["id"])) from error
    if text.lstrip().lower().startswith(("<!doctype html", "<html")):
        raise RefreshError("{} returned an HTML error page instead of table data".format(source["id"]))

    rows = [line.split("|") for line in text.splitlines() if line.strip()]
    if len(rows) < source.get("minimumRows", 51):
        raise RefreshError("{} contains too few table rows".format(source["id"]))
    columns = source.get("expectedColumns")
    if rows[0] != columns:
        raise RefreshError("{} table columns changed: {}".format(source["id"], rows[0]))

    records = []
    seen_geoids = {}
    exact_duplicates = 0
    for row in rows[1:]:
        if len(row) != len(columns) or not row[0]:
            raise RefreshError("{} contains a malformed table row".format(source["id"]))
        canonical = json.dumps(
            {"sourceId": source["id"], "columns": columns, "values": row},
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )
        record_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        previous_hash = seen_geoids.get(row[0])
        if previous_hash is not None:
            if previous_hash == record_hash:
                exact_duplicates += 1
                continue
            raise RefreshError("{} contains conflicting duplicate GEO_ID {}".format(source["id"], row[0]))
        seen_geoids[row[0]] = record_hash
        record = {
            "schemaVersion": RECORD_SCHEMA_VERSION,
            "recordHash": record_hash,
            "sourceId": source["id"],
            "sourceUrl": source["sourceUrl"],
            "downloadUrl": source["url"],
            "sourceTitle": source["title"],
            "publisher": source["publisher"],
            "dataset": source["dataset"],
            "table": source["table"],
            "license": source["license"],
            "population": source["population"],
            "unit": source.get("unit"),
            "limitations": source["limitations"],
            "reviewStatus": "unreviewed",
            "geoId": row[0],
            "values": dict(zip(columns, row)),
        }
        records.append(record)

    return {
        "bytes": len(body),
        "format": "pipe-delimited",
        "records": len(records),
        "exactDuplicateCopies": exact_duplicates,
    }, records


def validate_payload(source, body):
    return parse_payload(source, body)[0]


def atomic_write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_bytes(content)
    temporary.replace(path)


def refresh_one(source, cache_dir):
    source_id = source["id"]
    body_path = cache_dir / (source_id + ".payload")
    meta_path = cache_dir / (source_id + ".meta.json")
    records_path = cache_dir / (source_id + ".records.jsonl")
    source_config_sha256 = hashlib.sha256(
        json.dumps(
            {"recordSchemaVersion": RECORD_SCHEMA_VERSION, "source": source},
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
    ).hexdigest()
    previous_meta = {}
    previous_body = None
    if meta_path.exists() != body_path.exists():
        raise RefreshError("{} has an incomplete cache entry".format(source_id))
    if meta_path.exists():
        try:
            previous_meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            raise RefreshError("{} cache metadata is invalid".format(source_id)) from error
        previous_body = body_path.read_bytes()
        if hashlib.sha256(previous_body).hexdigest() != previous_meta.get("sha256"):
            raise RefreshError("{} cache checksum mismatch".format(source_id))
        if previous_meta.get("sourceUrl") != source["url"]:
            previous_meta = {}
            previous_body = None

    headers = {
        "Accept": "application/pdf, text/plain, application/octet-stream",
        "User-Agent": USER_AGENT,
    }
    if previous_meta.get("etag"):
        headers["If-None-Match"] = previous_meta["etag"]
    if previous_meta.get("lastModified"):
        headers["If-Modified-Since"] = previous_meta["lastModified"]
    request = urllib.request.Request(source["url"], headers=headers, method="GET")
    opener = urllib.request.build_opener(AllowlistedRedirectHandler())
    response_body = None
    response_headers = {}
    payload_info = None
    records = None
    records_reused = False
    for attempt in range(ATTEMPTS):
        try:
            with opener.open(request, timeout=TIMEOUT_SECONDS) as response:
                if not allowed_https_url(response.geturl()):
                    raise RefreshError("{} redirected outside the allowlist".format(source_id))
                response_body = response.read(MAX_BYTES + 1)
                response_headers = response.headers
                if len(response_body) > MAX_BYTES:
                    raise RefreshError("{} exceeded the {} byte response cap".format(source_id, MAX_BYTES))
            break
        except urllib.error.HTTPError as error:
            if error.code == 304 and previous_body is not None:
                response_body = previous_body
                response_headers = error.headers or {}
                cached_info = previous_meta.get("payloadInfo")
                if (
                    previous_meta.get("sourceConfigSha256") == source_config_sha256
                    and isinstance(cached_info, dict)
                    and cached_info.get("format") == source.get("format")
                ):
                    if source.get("format") == "pipe-delimited":
                        try:
                            cached_records = records_path.read_bytes()
                            records_reused = (
                                hashlib.sha256(cached_records).hexdigest()
                                == previous_meta.get("recordsSha256")
                            )
                        except OSError:
                            records_reused = False
                    else:
                        records_reused = not records_path.exists()
                    if records_reused:
                        payload_info = cached_info
                        records = None
                error.close()
                break
            if attempt + 1 == ATTEMPTS or error.code not in (408, 429, 500, 502, 503, 504):
                error.close()
                raise RefreshError("{} returned HTTP {}".format(source_id, error.code)) from error
            error.close()
            time.sleep(1)
        except (urllib.error.URLError, TimeoutError) as error:
            if attempt + 1 == ATTEMPTS:
                raise RefreshError(
                    "{} request failed after {} attempts: {}".format(source_id, ATTEMPTS, error)
                ) from error
            time.sleep(1)

    if response_body is None:
        raise RefreshError(source_id + " returned no response body")
    if payload_info is None:
        payload_info, records = parse_payload(source, response_body)
    digest = hashlib.sha256(response_body).hexdigest()
    changed = previous_meta.get("sha256") != digest
    checked_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    meta = {
        "sha256": digest,
        "etag": response_headers.get("ETag", previous_meta.get("etag")),
        "lastModified": response_headers.get("Last-Modified", previous_meta.get("lastModified")),
        "checkedAt": checked_at,
        "sourceUrl": source["url"],
    }
    if changed:
        atomic_write(body_path, response_body)
    if records is not None:
        if records:
            record_lines = "".join(
                json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
                for record in records
            ).encode("utf-8")
            atomic_write(records_path, record_lines)
            meta["recordsSha256"] = hashlib.sha256(record_lines).hexdigest()
        else:
            if records_path.exists():
                records_path.unlink()
            meta["recordsSha256"] = None
    else:
        meta["recordsSha256"] = previous_meta.get("recordsSha256")
    meta["sourceConfigSha256"] = source_config_sha256
    meta["payloadInfo"] = payload_info
    atomic_write(meta_path, (json.dumps(meta, sort_keys=True) + "\n").encode("utf-8"))

    provenance = {
        key: source[key]
        for key in (
            "publisher",
            "dataset",
            "table",
            "sourceUrl",
            "license",
            "population",
            "unit",
            "limitations",
        )
        if key in source
    }
    return {
        "id": source_id,
        "title": source["title"],
        "status": "updated" if changed else "unchanged",
        "processing": "cached" if records_reused else "parsed",
        "sha256": digest,
        "payloadFile": body_path.name,
        "recordsFile": records_path.name if records_path.exists() else None,
        "checkedAt": checked_at,
        "provenance": provenance,
        **payload_info,
    }


def collect(manifest, cache_dir, excluded_paths=()):
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    excluded = {Path(path).resolve() for path in excluded_paths if path is not None}
    results = []
    errors = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(MAX_WORKERS, len(manifest["sources"]))) as pool:
        futures = {
            pool.submit(refresh_one, source, cache_dir): source["id"]
            for source in manifest["sources"]
        }
        for future in concurrent.futures.as_completed(futures):
            source_id = futures[future]
            try:
                results.append(future.result())
            except Exception as error:
                errors.append({"id": source_id, "error": str(error)})
    results.sort(key=lambda result: result["id"])
    cache_bytes = sum(
        path.stat().st_size
        for path in cache_dir.rglob("*")
        if path.is_file() and path.resolve() not in excluded
    )
    if cache_bytes > MAX_ARTIFACT_BYTES:
        errors.append({
            "id": "storage-bound",
            "error": "Candidate cache is {} bytes; the per-run storage cap is {} bytes".format(
                cache_bytes, MAX_ARTIFACT_BYTES
            ),
        })
    errors.sort(key=lambda result: result["id"])
    return {
        "schemaVersion": 1,
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "runId": os.environ.get("GITHUB_RUN_ID"),
        "revision": os.environ.get("GITHUB_SHA"),
        "status": "failed" if errors else "success",
        "cacheOnly": True,
        "promotedToApplication": False,
        "sourceCount": len(manifest["sources"]),
        "successfulSources": len(results),
        "failedSources": len(errors),
        "recordCount": sum(item.get("records") or 0 for item in results),
        "exactDuplicateCopies": sum(item.get("exactDuplicateCopies", 0) for item in results),
        "candidateBytes": cache_bytes,
        "candidateByteLimit": MAX_ARTIFACT_BYTES,
        "sources": results,
        "errors": errors,
    }


def render_summary(report):
    lines = [
        "## Public Census collection",
        "",
        "Status: **{}**; {}/{} sources validated; {} unique table records; {} exact duplicate copies removed; {} / {} candidate bytes.".format(
            report.get("status", "failed"),
            report.get("successfulSources", 0),
            report.get("sourceCount", 0),
            report.get("recordCount", 0),
            report.get("exactDuplicateCopies", 0),
            report.get("candidateBytes", "unknown"),
            report.get("candidateByteLimit", "unknown"),
        ),
        "",
        "| Source | Result | Processing | Records | SHA-256 |",
        "| --- | --- | --- | ---: | --- |",
    ]
    for source in report.get("sources", []):
        lines.append(
            "| {} | {} | {} | {} | `{}` |".format(
                source["id"],
                source["status"],
                source.get("processing", "parsed"),
                source.get("records", "file hash only"),
                source["sha256"],
            )
        )
    if report.get("errors"):
        lines.extend(["", "**Errors**"])
        lines.extend("- {}: {}".format(item["id"], item["error"]) for item in report["errors"])
    lines.extend([
        "",
        "Results are unreviewed, versioned candidates; no application data is changed.",
        "",
        "Machine-readable report:",
        "",
        "```json",
        json.dumps(report, sort_keys=True, separators=(",", ":")),
        "```",
        "",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "data" / "public-refresh-manifest.json",
    )
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=Path(os.environ.get("MOUNTAIN_TOP_SOURCE_CACHE", Path.home() / ".cache" / "mountain-top" / "sources")),
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    try:
        manifest = load_manifest(args.manifest)
        args.cache_dir.mkdir(parents=True, exist_ok=True)
        atomic_write(
            args.cache_dir / "source-manifest.json",
            (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8"),
        )
        report = collect(
            manifest,
            args.cache_dir,
            excluded_paths=(args.output,) if args.output else (),
        )
    except (OSError, ValueError, RefreshError) as error:
        report = {
            "schemaVersion": 1,
            "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "runId": os.environ.get("GITHUB_RUN_ID"),
            "revision": os.environ.get("GITHUB_SHA"),
            "status": "failed",
            "cacheOnly": True,
            "promotedToApplication": False,
            "sourceCount": 0,
            "successfulSources": 0,
            "failedSources": 1,
            "recordCount": 0,
            "exactDuplicateCopies": 0,
            "sources": [],
            "errors": [{"id": "manifest-or-cache", "error": str(error)}],
        }
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    summary = render_summary(report)
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as output:
            output.write(summary)
    else:
        print(summary)
    if report["status"] != "success":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
