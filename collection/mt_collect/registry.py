"""Load and validate the configuration-driven source registry."""

import hashlib
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from . import jsonschema_lite

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = PACKAGE_ROOT.parent
DEFAULT_REGISTRY = PACKAGE_ROOT / "registry" / "sources.json"
REGISTRY_SCHEMA = PACKAGE_ROOT / "registry" / "source-registry.schema.json"
OPEN_STATUSES = {"public-domain", "cc0", "cc-by", "other-open"}
HARD_BYTE_CAP = 2 * 1024 * 1024 * 1024


class RegistryError(ValueError):
    pass


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_registry(path=DEFAULT_REGISTRY, schema_path=REGISTRY_SCHEMA):
    raw = Path(path).read_bytes()
    registry = json.loads(raw)
    problems = jsonschema_lite.errors(registry, read_json(schema_path))
    seen = set()
    for source in registry.get("sources", []) if isinstance(registry, dict) else []:
        problems += semantic_problems(source, seen)
    if problems:
        raise RegistryError("Invalid source registry: " + "; ".join(problems[:20]))
    registry["_sha256"] = hashlib.sha256(raw).hexdigest()
    return registry


def semantic_problems(source, seen_ids):
    sid = source.get("id", "?")
    found = []
    if sid in seen_ids:
        found.append("{}: duplicate source id".format(sid))
    seen_ids.add(sid)
    if "access" not in source or "rights" not in source:
        return found
    access, rights, limits = source["access"], source["rights"], source.get("limits", {})
    host = urlparse(access.get("url", "")).hostname
    if host not in access.get("allowedHosts", []):
        found.append("{}: access.url host is not in allowedHosts".format(sid))
    if source.get("kind") == "bulk-download" and limits.get("maxBytes", 0) > HARD_BYTE_CAP:
        found.append("{}: bulk maxBytes exceeds hard cap".format(sid))
    if source.get("kind") != "bulk-download" and limits.get("maxBytes", 0) > 64 * 1024 * 1024:
        found.append("{}: only bulk-download sources may exceed 64 MiB".format(sid))
    if bool(access.get("credentialEnv")) != bool(access.get("credentialParam") or access.get("credentialHeader")):
        found.append("{}: credentialEnv needs exactly one of credentialParam/credentialHeader".format(sid))
    if access.get("credentialParam") and access.get("credentialHeader"):
        found.append("{}: choose credentialParam or credentialHeader, not both".format(sid))
    if source.get("enabled"):
        # An enabled source must have terms that a human has actually checked.
        if not rights.get("termsCheckedOn") or not rights.get("termsUrl"):
            found.append("{}: enabled sources need termsUrl and termsCheckedOn".format(sid))
        if rights.get("status") in ("unverified", "unknown", "restricted"):
            found.append("{}: enabled sources cannot have rights status {}".format(sid, rights.get("status")))
    if rights.get("displayMode") == "media-cleared" and rights.get("status") not in OPEN_STATUSES:
        found.append("{}: media-cleared requires an open rights status".format(sid))
    if rights.get("status") in ("unverified", "unknown", "restricted") and rights.get("displayMode") == "media-cleared":
        found.append("{}: unverified rights cannot be media-cleared".format(sid))
    if not rights.get("storagePermitted") and rights.get("displayMode") == "media-cleared":
        found.append("{}: media-cleared needs storagePermitted".format(sid))
    if rights.get("termsCheckedOn"):
        try:
            if date.fromisoformat(rights["termsCheckedOn"]) > date.today():
                found.append("{}: termsCheckedOn is in the future".format(sid))
        except ValueError:
            pass
    fmt = source.get("format")
    payload = source.get("payload", {})
    if fmt == "xml" and not payload.get("recordTag"):
        found.append("{}: xml sources need payload.recordTag".format(sid))
    if fmt == "pipe-delimited" and payload.get("delimiter", "|") != "|":
        found.append("{}: pipe-delimited sources must use '|'".format(sid))
    mapping = source.get("mapping", {})
    if source.get("kind") in ("museum-api", "bulk-download") and mapping and "title" not in mapping:
        found.append("{}: museum metadata sources need mapping.title".format(sid))
    if source.get("kind") == "museum-api" and not ({"objectUrl", "objectUrlTemplate"} & set(mapping)):
        found.append("{}: museum-api sources need mapping.objectUrl or mapping.objectUrlTemplate".format(sid))
    return found


def source_by_id(registry, source_id):
    for source in registry["sources"]:
        if source["id"] == source_id:
            return source
    raise RegistryError("Unknown source id: " + source_id)
