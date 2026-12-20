"""Format parsers and record normalisation (deterministic; no AI)."""

import csv
import hashlib
import io
import json
import re
import xml.etree.ElementTree as ET
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from . import jsonschema_lite


class PayloadError(ValueError):
    pass


def canonical_json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def dig(record, dotted):
    node = record
    for part in dotted.split("."):
        if isinstance(node, dict) and part in node:
            node = node[part]
        else:
            return None
    return node


def normalize_url(url):
    """Canonical form for duplicate detection: lower-case host, no fragment, tracking or default port."""
    parsed = urlparse(url.strip())
    host = (parsed.hostname or "").lower()
    port = parsed.port
    netloc = host if port in (None, 80, 443) else "{}:{}".format(host, port)
    query = sorted((k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True)
                   if not k.lower().startswith("utm_") and k.lower() not in {"fbclid", "gclid", "ref"})
    path = re.sub(r"/{2,}", "/", parsed.path).rstrip("/") or "/"
    return urlunparse((parsed.scheme.lower(), netloc, path, "", urlencode(query), ""))


def _read_text(stream):
    """Decode without letting the wrapper close the caller's stream."""
    stream.seek(0)
    wrapper = io.TextIOWrapper(stream, encoding="utf-8", newline="")
    try:
        return wrapper.read()
    finally:
        wrapper.detach()


def parse_payload(source, stream):
    """Return a list of raw record dicts and the observed column names (if tabular)."""
    fmt, payload = source["format"], source["payload"]
    if fmt == "json":
        try:
            data = json.loads(_read_text(stream))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise PayloadError("Payload is not valid UTF-8 JSON: {}".format(error)) from error
        node = dig(data, payload["recordsPath"]) if payload.get("recordsPath") else data
        if isinstance(node, dict):
            node = [node]
        if not isinstance(node, list) or not all(isinstance(item, dict) for item in node):
            raise PayloadError("JSON records path did not resolve to a list of objects")
        return node, None
    if fmt in ("csv", "pipe-delimited"):
        delimiter = payload.get("delimiter") or ("|" if fmt == "pipe-delimited" else ",")
        try:
            text = _read_text(stream)
            if text[:512].lstrip().lower().startswith(("<!doctype html", "<html")):
                raise PayloadError("Received an HTML page instead of tabular data")
            reader = csv.reader(io.StringIO(text, newline=""), delimiter=delimiter)
            rows = [row for row in reader if row]
        except UnicodeDecodeError as error:
            raise PayloadError("Payload is not UTF-8 text") from error
        if not rows:
            raise PayloadError("Table is empty")
        columns = rows[0]
        records = []
        for row in rows[1:]:
            if len(row) != len(columns):
                raise PayloadError("Malformed row: expected {} columns, found {}".format(len(columns), len(row)))
            records.append(dict(zip(columns, row)))
        return records, columns
    if fmt == "xml":
        stream.seek(0)
        raw = stream.read()
        if re.search(rb"<!(DOCTYPE|ENTITY)", raw[:65536], re.IGNORECASE):
            raise PayloadError("XML with DOCTYPE or entity declarations is refused")
        try:
            root = ET.fromstring(raw)
        except ET.ParseError as error:
            raise PayloadError("Payload is not well-formed XML: {}".format(error)) from error
        tag = payload["recordTag"]
        records = [_xml_record(node) for node in root.iter() if _local(node.tag) == tag]
        return records, None
    if fmt == "pdf":
        stream.seek(0)
        body = stream.read()
        if not body.startswith(b"%PDF-"):
            raise PayloadError("Payload is not a PDF")
        return [{payload["idField"]: sha256_bytes(body), "bytes": len(body)}], None
    raise PayloadError("Unsupported format " + fmt)


def sha256_bytes(body):
    return hashlib.sha256(body).hexdigest()


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def _xml_record(node):
    record = {k.rsplit("}", 1)[-1]: v for k, v in node.attrib.items()}
    for child in node:
        name = _local(child.tag)
        value = _xml_record(child) if len(child) else (child.text or "").strip()
        if name in record:
            existing = record[name]
            record[name] = existing + [value] if isinstance(existing, list) else [existing, value]
        else:
            record[name] = value
    if not len(node) and (node.text or "").strip() and "#text" not in record:
        record["#text"] = node.text.strip()
    return record


def validate_payload(source, records, columns):
    payload = source["payload"]
    if payload.get("expectedColumns") and columns != payload["expectedColumns"]:
        raise PayloadError("Columns changed: {}".format(columns))
    if len(records) < payload.get("minRecords", 0):
        raise PayloadError("Only {} records; at least {} expected".format(len(records), payload["minRecords"]))
    if payload.get("maxRecords") and len(records) > payload["maxRecords"]:
        raise PayloadError("{} records exceeds maxRecords".format(len(records)))
    id_field = payload["idField"]
    seen = set()
    for index, record in enumerate(records):
        for name in [id_field] + payload.get("requiredFields", []):
            if dig(record, name) in (None, ""):
                raise PayloadError("Record {} lacks required field {}".format(index, name))
        key = str(dig(record, id_field))
        if key in seen:
            raise PayloadError("Duplicate record id within payload: " + key)
        seen.add(key)
        if payload.get("recordSchema"):
            problems = jsonschema_lite.errors(record, payload["recordSchema"])
            if problems:
                raise PayloadError("Record {} violates recordSchema: {}".format(index, problems[0]))


def normalize_record(source, raw):
    """Return the normalised candidate. Item-level rights never inherit from the source level."""
    payload, mapping = source["payload"], source.get("mapping", {})
    record_id = str(dig(raw, payload["idField"]))
    normalized = {"sourceRecordId": record_id}
    for name in ("title", "objectUrl", "date", "creator", "imageUrl", "accession"):
        if mapping.get(name):
            value = dig(raw, mapping[name])
            if value not in (None, ""):
                normalized[name] = value if isinstance(value, (int, float)) else str(value)
    if mapping.get("objectUrlTemplate") and "objectUrl" not in normalized:
        normalized["objectUrl"] = mapping["objectUrlTemplate"].format(id=record_id)
    normalized["institution"] = mapping.get("institution") or source["publisher"]
    if mapping.get("placeId") and mapping.get("year"):
        place, year = dig(raw, mapping["placeId"]), dig(raw, mapping["year"])
        if place not in (None, "") and year not in (None, ""):
            normalized["workKey"] = "{}:{}".format(str(place).zfill(2), int(year))
    flag = dig(raw, mapping["publicDomainField"]) if mapping.get("publicDomainField") else None
    open_source = source["rights"]["status"] in ("public-domain", "cc0", "cc-by", "other-open")
    item_open = flag is True or str(flag).lower() == "true"
    normalized["itemRights"] = {
        "status": "public-domain" if (item_open and open_source) else "unverified",
        "displayMode": "link-only",
        "basis": "item flag {} and source license {}".format(mapping.get("publicDomainField") or "none", source["rights"].get("licenseId")),
    }
    url = normalized.get("objectUrl")
    if url:
        normalized["dedupeKey"] = "url:" + normalize_url(url)
    elif normalized.get("accession"):
        normalized["dedupeKey"] = "acc:{}:{}".format(normalized["institution"].lower(), normalized["accession"])
    else:
        normalized["dedupeKey"] = "src:{}:{}".format(source["id"], record_id)
    normalized["raw"] = raw
    return normalized


def content_hash(normalized):
    return sha256_text(canonical_json(normalized))
