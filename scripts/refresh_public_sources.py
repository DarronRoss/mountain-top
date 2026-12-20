"""Fetch allowlisted public aggregate source files into a bounded, review-only cache."""

import argparse
import concurrent.futures
import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse


ALLOWED_HOSTS = {"www2.census.gov"}
MAX_BYTES = 2 * 1024 * 1024
TIMEOUT_SECONDS = 15
ATTEMPTS = 2
USER_AGENT = "MountainTop-public-source-refresh/1.0 (read-only; aggregate data)"


class RefreshError(Exception):
    pass


class AllowlistedRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        parsed = urlparse(new_url)
        if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
            raise RefreshError("Redirect leaves the HTTPS source allowlist")
        return super().redirect_request(request, response, code, message, headers, new_url)


def load_manifest(path):
    manifest = json.loads(Path(path).read_text(encoding="utf-8"))
    if manifest.get("schemaVersion") != 1 or not isinstance(manifest.get("sources"), list):
        raise RefreshError("Unsupported public-source manifest")
    ids = set()
    for source in manifest["sources"]:
        source_id = source.get("id")
        parsed = urlparse(source.get("url", ""))
        if not source_id or source_id in ids:
            raise RefreshError("Source IDs must be present and unique")
        if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
            raise RefreshError("Source URL is not on the HTTPS allowlist: " + str(source_id))
        ids.add(source_id)
    return manifest


def validate_payload(source, body):
    if source.get("format") == "pdf":
        if not body.startswith(b"%PDF-") or len(body) < 10000:
            raise RefreshError("{} is not a valid Census PDF payload".format(source["id"]))
        return {"bytes": len(body), "format": "pdf"}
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
    if rows[0] != source.get("expectedColumns"):
        raise RefreshError("{} table columns changed: {}".format(source["id"], rows[0]))
    expected_count = len(rows[0])
    geoids = []
    for row in rows[1:]:
        if len(row) != expected_count or not row[0]:
            raise RefreshError("{} contains a malformed table row".format(source["id"]))
        geoids.append(row[0])
    if len(geoids) != len(set(geoids)):
        raise RefreshError("{} contains duplicate GEO_ID records".format(source["id"]))
    return {"bytes": len(body), "format": "pipe-delimited", "records": len(geoids)}


def atomic_write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_bytes(content)
    temporary.replace(path)


def refresh_one(source, cache_dir):
    source_id = source["id"]
    body_path = cache_dir / (source_id + ".payload")
    meta_path = cache_dir / (source_id + ".meta.json")
    previous_meta = {}
    previous_body = None
    if meta_path.exists() and body_path.exists():
        previous_meta = json.loads(meta_path.read_text(encoding="utf-8"))
        previous_body = body_path.read_bytes()
        if hashlib.sha256(previous_body).hexdigest() != previous_meta.get("sha256"):
            raise RefreshError("{} cache checksum mismatch".format(source_id))

    headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
    if previous_meta.get("etag"):
        headers["If-None-Match"] = previous_meta["etag"]
    if previous_meta.get("lastModified"):
        headers["If-Modified-Since"] = previous_meta["lastModified"]
    request = urllib.request.Request(source["url"], headers=headers, method="GET")
    opener = urllib.request.build_opener(AllowlistedRedirectHandler())
    response_body = None
    response_headers = {}
    for attempt in range(ATTEMPTS):
        try:
            with opener.open(request, timeout=TIMEOUT_SECONDS) as response:
                if urlparse(response.geturl()).hostname not in ALLOWED_HOSTS:
                    raise RefreshError("{} redirected outside the allowlist".format(source_id))
                response_body = response.read(MAX_BYTES + 1)
                response_headers = response.headers
                if len(response_body) > MAX_BYTES:
                    raise RefreshError("{} exceeded the {} byte response cap".format(source_id, MAX_BYTES))
            break
        except urllib.error.HTTPError as error:
            if error.code == 304 and previous_body is not None:
                response_body = previous_body
                response_headers = error.headers
                break
            if attempt + 1 == ATTEMPTS or error.code not in (408, 429, 500, 502, 503, 504):
                raise RefreshError("{} returned HTTP {}".format(source_id, error.code)) from error
            time.sleep(1)
        except (urllib.error.URLError, TimeoutError) as error:
            if attempt + 1 == ATTEMPTS:
                raise RefreshError("{} request failed after {} attempts: {}".format(source_id, ATTEMPTS, error)) from error
            time.sleep(1)

    if response_body is None:
        raise RefreshError(source_id + " returned no response body")
    payload_info = validate_payload(source, response_body)
    digest = hashlib.sha256(response_body).hexdigest()
    changed = previous_meta.get("sha256") != digest
    meta = {
        "sha256": digest,
        "etag": response_headers.get("ETag", previous_meta.get("etag")),
        "lastModified": response_headers.get("Last-Modified", previous_meta.get("lastModified")),
        "checkedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sourceUrl": source["url"],
    }
    atomic_write(body_path, response_body)
    atomic_write(meta_path, (json.dumps(meta, sort_keys=True) + "\n").encode("utf-8"))
    return {
        "id": source_id,
        "status": "updated" if changed else "unchanged",
        "sha256": digest,
        **payload_info,
        "sourceUrl": source["url"],
    }


def refresh(manifest, cache_dir):
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    results = []
    errors = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures = {pool.submit(refresh_one, source, cache_dir): source["id"] for source in manifest["sources"]}
        for future in concurrent.futures.as_completed(futures):
            source_id = futures[future]
            try:
                results.append(future.result())
            except Exception as error:
                errors.append({"id": source_id, "error": str(error)})
    results.sort(key=lambda result: result["id"])
    errors.sort(key=lambda result: result["id"])
    return {
        "schemaVersion": 1,
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "failed" if errors else "success",
        "cacheOnly": True,
        "promotedToApplication": False,
        "results": results,
        "errors": errors,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path(__file__).resolve().parents[1] / "data" / "public-refresh-manifest.json")
    parser.add_argument("--cache-dir", type=Path, default=Path(os.environ.get("MOUNTAIN_TOP_SOURCE_CACHE", Path.home() / ".cache" / "mountain-top" / "sources")))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = None
    try:
        report = refresh(load_manifest(args.manifest), args.cache_dir)
    except Exception as error:
        report = {
            "schemaVersion": 1,
            "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "status": "failed",
            "cacheOnly": True,
            "promotedToApplication": False,
            "results": [],
            "errors": [{"id": "manifest-or-cache", "error": str(error)}],
        }
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(json.dumps(report, separators=(",", ":"), sort_keys=True))
    if report["status"] != "success":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
