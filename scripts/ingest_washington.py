"""Validate, reconcile, and deduplicate Washington research import packages."""

import argparse
import datetime as dt
import hashlib
import json
import math
import re
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from checkpoint_dashboard import index_candidates, read_matrix_cells
from production_report import read_json


SUPPORTED_SCHEMA_KEYS = {
    "$defs",
    "$ref",
    "$schema",
    "additionalProperties",
    "allOf",
    "const",
    "enum",
    "format",
    "if",
    "items",
    "maxItems",
    "minItems",
    "minLength",
    "pattern",
    "properties",
    "required",
    "then",
    "title",
    "type",
    "uniqueItems",
}


def canonical_json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256(value):
    payload = value if isinstance(value, bytes) else canonical_json(value).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def normalize_url(value):
    parsed = urlsplit(value)
    if parsed.scheme.lower() not in ("http", "https") or not parsed.hostname:
        raise ValueError("URL must be an absolute HTTP(S) URL: " + value)
    hostname = parsed.hostname.lower()
    port = parsed.port
    netloc = hostname if port is None or (parsed.scheme.lower(), port) in {
        ("http", 80),
        ("https", 443),
    } else "{}:{}".format(hostname, port)
    query = [
        (key, val)
        for key, val in parse_qsl(parsed.query, keep_blank_values=True)
        if not key.lower().startswith("utm_")
    ]
    return urlunsplit(
        (parsed.scheme.lower(), netloc, parsed.path or "/", urlencode(sorted(query)), "")
    )


def _resolve_ref(reference, root_schema):
    if not reference.startswith("#/"):
        raise ValueError("Only local JSON Schema references are supported: " + reference)
    node = root_schema
    for token in reference[2:].split("/"):
        token = token.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict) or token not in node:
            raise ValueError("Unresolved JSON Schema reference: " + reference)
        node = node[token]
    return node


def _check_schema_keywords(schema, location="$", root_schema=None):
    root_schema = root_schema or schema
    if isinstance(schema, list):
        for index, value in enumerate(schema):
            _check_schema_keywords(
                value, "{}[{}]".format(location, index), root_schema
            )
    elif isinstance(schema, dict):
        unsupported = set(schema) - SUPPORTED_SCHEMA_KEYS
        if unsupported:
            raise ValueError(
                "Unsupported JSON Schema keywords at {}: {}".format(
                    location, ", ".join(sorted(unsupported))
                )
            )
        if "$ref" in schema:
            _resolve_ref(schema["$ref"], root_schema)
        for key in ("properties", "$defs"):
            for name, value in schema.get(key, {}).items():
                _check_schema_keywords(
                    value, "{}.{}[{}]".format(location, key, name), root_schema
                )
        for key in ("items", "additionalProperties", "if", "then"):
            value = schema.get(key)
            if isinstance(value, dict):
                _check_schema_keywords(
                    value, "{}.{}".format(location, key), root_schema
                )
        for key in ("allOf",):
            _check_schema_keywords(
                schema.get(key, []), "{}.{}".format(location, key), root_schema
            )


def _matches_type(value, expected):
    types = expected if isinstance(expected, list) else [expected]
    for kind in types:
        if kind == "null" and value is None:
            return True
        if kind == "object" and isinstance(value, dict):
            return True
        if kind == "array" and isinstance(value, list):
            return True
        if kind == "string" and isinstance(value, str):
            return True
        if kind == "boolean" and isinstance(value, bool):
            return True
        if kind == "integer" and isinstance(value, int) and not isinstance(value, bool):
            return True
        if kind == "number" and isinstance(value, (int, float)) and not isinstance(value, bool):
            return math.isfinite(value)
    return False


def _format_valid(value, format_name):
    if format_name == "uri":
        try:
            parsed = urlsplit(value)
            _ = parsed.port
            return parsed.scheme in ("http", "https") and bool(parsed.netloc)
        except ValueError:
            return False
    if format_name == "date":
        try:
            dt.date.fromisoformat(value)
            return True
        except ValueError:
            return False
    return True


def validate_instance(instance, schema, root_schema=None, location="$"):
    """Validate the JSON Schema subset used by the checked-in Washington schema."""
    root_schema = root_schema or schema
    errors = []
    if "$ref" in schema:
        errors.extend(
            validate_instance(
                instance,
                _resolve_ref(schema["$ref"], root_schema),
                root_schema,
                location,
            )
        )
    expected_type = schema.get("type")
    if expected_type is not None and not _matches_type(instance, expected_type):
        return [
            "{}: expected {}, got {}".format(
                location, expected_type, type(instance).__name__
            )
        ]
    if "const" in schema and (
        type(instance) is not type(schema["const"]) or instance != schema["const"]
    ):
        errors.append("{}: value must equal {!r}".format(location, schema["const"]))
    if "enum" in schema and not any(
        type(instance) is type(candidate) and instance == candidate
        for candidate in schema["enum"]
    ):
        errors.append("{}: value is not in the allowed enum".format(location))
    if isinstance(instance, str):
        if len(instance) < schema.get("minLength", 0):
            errors.append("{}: string is shorter than minLength".format(location))
        pattern = schema.get("pattern")
        if pattern and re.search(pattern, instance) is None:
            errors.append("{}: string does not match required pattern".format(location))
        format_name = schema.get("format")
        if format_name and not _format_valid(instance, format_name):
            errors.append("{}: invalid {} format".format(location, format_name))
    if isinstance(instance, dict):
        for name in schema.get("required", []):
            if name not in instance:
                errors.append("{}: missing required property {!r}".format(location, name))
        properties = schema.get("properties", {})
        for name, value in instance.items():
            if name in properties:
                errors.extend(
                    validate_instance(
                        value,
                        properties[name],
                        root_schema,
                        "{}.{}".format(location, name),
                    )
                )
            elif schema.get("additionalProperties") is False:
                errors.append("{}: unexpected property {!r}".format(location, name))
            elif isinstance(schema.get("additionalProperties"), dict):
                errors.extend(
                    validate_instance(
                        value,
                        schema["additionalProperties"],
                        root_schema,
                        "{}.{}".format(location, name),
                    )
                )
    if isinstance(instance, list):
        if len(instance) < schema.get("minItems", 0):
            errors.append("{}: array is shorter than minItems".format(location))
        if len(instance) > schema.get("maxItems", math.inf):
            errors.append("{}: array exceeds maxItems".format(location))
        if schema.get("uniqueItems"):
            encoded = [canonical_json(value) for value in instance]
            if len(set(encoded)) != len(encoded):
                errors.append("{}: array items must be unique".format(location))
        item_schema = schema.get("items")
        if item_schema:
            for index, value in enumerate(instance):
                errors.extend(
                    validate_instance(
                        value, item_schema, root_schema, "{}[{}]".format(location, index)
                    )
                )
    for subschema in schema.get("allOf", []):
        errors.extend(validate_instance(instance, subschema, root_schema, location))
    condition = schema.get("if")
    if condition is not None and not validate_instance(
        instance, condition, root_schema, location
    ):
        then_schema = schema.get("then")
        if then_schema:
            errors.extend(validate_instance(instance, then_schema, root_schema, location))
    return errors


def _existing_evidence(root):
    indexed, _active, held_keys = index_candidates(root)
    by_key_and_url = {}
    by_url = {}
    by_key = {}
    for item in indexed["_index"]:
        record = item["record"]
        url = record.get("url") or record.get("source")
        if not isinstance(url, str):
            continue
        try:
            normalized = normalize_url(url)
        except ValueError:
            continue
        reference = "sha256:" + item["recordHash"]
        by_url.setdefault(normalized, []).append(reference)
        for key in item["workKeys"]:
            by_key_and_url.setdefault((key, normalized), []).append(reference)
            by_key.setdefault(key, []).append(
                {
                    "recordHash": item["recordHash"],
                    "sourcePaths": item["sourcePaths"],
                    "title": record.get("title"),
                    "url": url,
                }
            )
    return by_key_and_url, by_url, held_keys, by_key


def _validate_reconciliation(
    batch,
    root,
    package_name,
    package_hash,
    seen,
    seen_metric_values,
    prior_package_url,
):
    errors = []
    warnings = []
    provenance = []
    duplicate_findings = []
    metric_conflicts = []
    baseline_metric_matches = []
    missing_data = []
    rights_counts = {"mediaCleared": 0, "linkOnly": 0, "blocked": 0, "unverified": 0}
    city_registry = read_json(root / "data" / "wealth-validation-queue.json")
    city_ids = city_registry["cities"]
    state_ids = city_registry["states"]
    place_ids = {**city_ids, **state_ids}
    years = set(city_registry["years"])
    matrix_cells = read_matrix_cells(root, city_registry)
    baseline = read_json(root / "data" / "us-opportunities-state-baseline.json")
    by_fips = {row["fips"]: row for row in baseline["states"]}
    historical_state_data = read_json(root / "data" / "state-economic-evidence.json")
    existing_same_key_url, existing_by_url, held_keys, existing_by_key = (
        _existing_evidence(root)
    )
    records = batch["records"]
    report_rows = []
    for collection in ("historicalCandidates", "stateMetrics", "opportunityPrograms"):
        for index, record in enumerate(records[collection]):
            record_path = "records.{}[{}]".format(collection, index)
            source = record.get("source") if collection != "opportunityPrograms" else None
            source_url = source["url"] if source else record["officialUrl"]
            normalized = normalize_url(source_url)
            dedupe = record["deduplication"]
            source_id = dedupe["canonicalSourceId"]
            if dedupe["normalizedUrl"] != normalized:
                errors.append(
                    "{}: normalizedUrl does not match the canonical source URL".format(
                        record_path
                    )
                )

            work_key = None
            if collection == "historicalCandidates":
                work_key = record["workKey"]
                place_id, checkpoint = work_key.split(":")
                if (
                    place_id != record["placeId"]
                    or int(checkpoint) != record["checkpoint"]
                    or place_ids.get(place_id) != record["place"]
                    or int(checkpoint) not in years
                ):
                    errors.append(
                        "{}: workKey/place/checkpoint does not match canonical city/state roster".format(
                            record_path
                        )
                    )
                if work_key in held_keys:
                    errors.append(
                        "{}: held evidence key {} cannot accept a new import".format(
                            record_path, work_key
                        )
                    )
                if place_id in matrix_cells and int(checkpoint) in years:
                    matrix_marker = matrix_cells[place_id][int(checkpoint)]
                    inventory_status = (
                        "listed" if matrix_marker != "·" else "missing"
                    )
                else:
                    matrix_marker = None
                    inventory_status = "unreconciled"
                rights = record["rights"]
                if rights["status"] in ("unknown", "restricted", "unverified") and rights[
                    "displayMode"
                ] == "media-cleared":
                    errors.append("{}: unverified/restricted imagery cannot be media-cleared".format(record_path))
                rights_counts[
                    {
                        "media-cleared": "mediaCleared",
                        "link-only": "linkOnly",
                        "blocked": "blocked",
                    }[rights["displayMode"]]
                ] += 1
                if rights["status"] in ("unknown", "unverified"):
                    rights_counts["unverified"] += 1
            elif collection == "stateMetrics":
                matrix_marker = None
                inventory_status = "not-applicable-to-modern-state-metric"
                state = by_fips.get(record["stateFips"])
                if state is None or state["name"] != record["state"]:
                    errors.append(
                        "{}: state name and FIPS do not match the canonical 50-state baseline".format(
                            record_path
                        )
                    )
                if record["value"] is None:
                    missing_data.append(
                        {
                            "record": record_path,
                            "package": package_name,
                            "stateFips": record["stateFips"],
                            "metric": record["metric"],
                            "observationPeriod": record["observationPeriod"],
                            "reason": record["missingReason"],
                        }
                    )
                metric_token = re.sub(
                    r"[^a-z0-9]+", "", record["metric"].lower()
                )
                metric_name = {
                    "poverty": "poverty",
                    "povertyrate": "poverty",
                    "officialpovertyrate": "poverty",
                    "peoplebelowpovertyrate": "poverty",
                    "medianincome": "medianHouseholdIncome",
                    "medianhouseholdincome": "medianHouseholdIncome",
                    "grossrent": "medianGrossRent",
                    "mediangrossrent": "medianGrossRent",
                }.get(metric_token)
                observation_year = re.search(
                    r"\b(?:19|20)\d{2}\b", record["observationPeriod"]
                )
                observation_year = int(observation_year.group()) if observation_year else None
                identity = (
                    record["stateFips"],
                    metric_token,
                    record["observationPeriod"],
                )
                previous_value = seen_metric_values.get(identity)
                if previous_value is not None:
                    prior_value, prior_path, prior_package = previous_value
                    if record["value"] != prior_value:
                        conflict = {
                            "records": [prior_path, record_path],
                            "packages": [prior_package, package_name],
                            "stateFips": record["stateFips"],
                            "metric": record["metric"],
                            "observationPeriod": record["observationPeriod"],
                            "values": [prior_value, record["value"]],
                        }
                        metric_conflicts.append(conflict)
                        errors.append(
                            "{}: conflicting values for one state metric and observation period".format(
                                record_path
                            )
                        )
                    elif normalized != prior_package_url.get(identity):
                        warnings.append(
                            "{}: a second source supports the same state metric/period; preserve both citations and compare methods".format(
                                record_path
                            )
                        )
                else:
                    seen_metric_values[identity] = (
                        record["value"],
                        record_path,
                        package_name,
                    )
                    prior_package_url[identity] = normalized
                existing_value = None
                existing_reference = None
                if state is not None and metric_name:
                    if (
                        observation_year == baseline.get("observationYear")
                        and metric_name in (
                            "poverty",
                            "medianHouseholdIncome",
                            "medianGrossRent",
                        )
                    ):
                        existing_value = state[metric_name]["estimate"]
                        existing_reference = "baseline:{}:{}:{}".format(
                            record["stateFips"], metric_name, observation_year
                        )
                    elif (
                        metric_name == "poverty"
                        and str(observation_year) in historical_state_data["data"]
                        .get(record["state"], {})
                        .get("history", {})
                    ):
                        existing_value = historical_state_data["data"][
                            record["state"]
                        ]["history"][str(observation_year)]["percentage"]
                        existing_reference = "history:{}:poverty:{}".format(
                            record["stateFips"], observation_year
                        )
                if existing_reference:
                    if record["value"] is None or not math.isclose(
                        float(record["value"]),
                        float(existing_value),
                        rel_tol=0,
                        abs_tol=0.005,
                    ):
                        conflict = {
                            "record": record_path,
                            "package": package_name,
                            "existingReference": existing_reference,
                            "stateFips": record["stateFips"],
                            "metric": record["metric"],
                            "observationPeriod": record["observationPeriod"],
                            "newValue": record["value"],
                            "existingValue": existing_value,
                        }
                        metric_conflicts.append(conflict)
                        errors.append(
                            "{}: value conflicts with checked repository state data ({})".format(
                                record_path, existing_reference
                            )
                        )
                    else:
                        baseline_metric_matches.append(
                            {
                                "record": record_path,
                                "package": package_name,
                                "existingReference": existing_reference,
                                "value": record["value"],
                            }
                        )
            else:
                matrix_marker = None
                inventory_status = "not-applicable-to-opportunity-program"
                scope = record["scope"]
                for fips in scope["stateFips"]:
                    if fips not in by_fips:
                        errors.append(
                            "{}: unknown state FIPS {}".format(record_path, fips)
                        )
                for geoid in scope["placeFips"]:
                    if geoid[:2] not in by_fips:
                        errors.append(
                            "{}: place FIPS has no canonical state prefix".format(record_path)
                        )
                for geoid in scope["countyFips"]:
                    if geoid[:2] not in by_fips:
                        errors.append(
                            "{}: county FIPS has no canonical state prefix".format(record_path)
                        )

            prior_refs = []
            if work_key:
                prior_refs.extend(existing_same_key_url.get((work_key, normalized), []))
                key_evidence = existing_by_key.get(work_key, [])
                if key_evidence and not prior_refs:
                    warnings.append(
                        "{}: {} already has indexed candidate evidence; route new material to review rather than repeating discovery".format(
                            work_key, len(key_evidence)
                        )
                    )
            else:
                key_evidence = []
            if collection == "opportunityPrograms":
                current = read_json(root / "data" / "us-opportunity-program-pilot.json")
                for existing in current["programs"]:
                    if existing["id"] == record["id"]:
                        prior_refs.append("program-id:" + existing["id"])
                    elif normalize_url(existing["officialUrl"]) == normalized:
                        prior_refs.append("program-url:" + existing["id"])
            prior_refs = sorted(set(prior_refs))
            collision_key = (
                collection,
                work_key or record.get("id") or (
                    record.get("stateFips"),
                    record.get("metric"),
                    record.get("observationPeriod"),
                ),
                normalized,
            )
            source_identity_key = (
                collection,
                work_key or record.get("id") or (
                    record.get("stateFips"),
                    record.get("metric"),
                    record.get("observationPeriod"),
                ),
                source_id,
            )
            prior_package_ref = seen.get(collision_key) or seen.get(source_identity_key)
            all_duplicate_refs = prior_refs + ([prior_package_ref] if prior_package_ref else [])
            all_duplicate_refs = sorted(set(all_duplicate_refs))
            supplied_refs = set(dedupe["duplicateOf"])
            related_refs = sorted(
                set(existing_by_url.get(normalized, [])) - set(prior_refs)
            )
            if all_duplicate_refs:
                if dedupe["existingMatch"] not in ("checked", "possible"):
                    errors.append(
                        "{}: duplicate evidence found but existingMatch is {!r}".format(
                            record_path, dedupe["existingMatch"]
                        )
                    )
                if not supplied_refs.intersection(all_duplicate_refs):
                    errors.append(
                        "{}: duplicateOf must cite one of {}".format(
                            record_path, ", ".join(all_duplicate_refs)
                        )
                    )
                duplicate_findings.append(
                    {
                        "record": record_path,
                        "package": package_name,
                        "workKey": work_key,
                        "checkpointScope": (
                            "city"
                            if work_key and work_key.split(":")[0] in city_ids
                            else "state"
                            if work_key
                            else None
                        ),
                        "existingWorkKeyEvidence": key_evidence,
                        "canonicalSourceId": source_id,
                        "matches": all_duplicate_refs,
                        "disposition": "excluded-from-normalized-output",
                    }
                )
            elif dedupe["existingMatch"] != "none" or supplied_refs:
                if (
                    dedupe["existingMatch"] == "possible"
                    and related_refs
                    and supplied_refs.intersection(related_refs)
                ):
                    warnings.append(
                        "{}: source URL is already cited for another work key; confirm date and scope".format(
                            record_path
                        )
                    )
                else:
                    errors.append(
                        "{}: declared duplicate match is not present in the repository/package index".format(
                            record_path
                        )
                    )
            elif related_refs:
                errors.append(
                    "{}: source URL exists for another work key; mark existingMatch=possible and cite the matching hash".format(
                        record_path
                    )
                )
            if related_refs and dedupe["existingMatch"] == "possible" and supplied_refs.intersection(related_refs):
                warnings.append(
                    "{}: source URL is already cited for another work key; confirm date and scope".format(
                        record_path
                    )
                )
            if not prior_package_ref:
                package_ref = "package:{}#{}".format(package_name, record_path)
                seen[collision_key] = package_ref
                seen[source_identity_key] = package_ref

            record_hash = sha256(record)
            provenance.append(
                {
                    "package": package_name,
                    "packageSha256": package_hash,
                    "recordPath": record_path,
                    "recordSha256": record_hash,
                    "workKey": work_key,
                    "checkpointScope": (
                        "city"
                        if work_key and work_key.split(":")[0] in city_ids
                        else "state"
                        if work_key
                        else None
                    ),
                    "sourceId": source_id,
                    "canonicalUrl": normalized,
                    "sourceTitle": source["title"] if source else record["title"],
                    "sourceInstitution": source["institution"] if source else record["operator"],
                    "sourceLocator": source["locator"] if source else record["officialUrl"],
                    "actualDate": source["actualDate"] if source else record["checkedOn"],
                    "checkedOn": source["checkedOn"] if source else record["checkedOn"],
                    "checkpointSourceInventoryMarker": matrix_marker,
                    "checkpointSourceInventoryStatus": inventory_status,
                }
            )
            report_rows.append(
                {
                    "collection": collection,
                    "recordPath": record_path,
                    "workKey": work_key,
                    "recordSha256": record_hash,
                    "duplicate": bool(all_duplicate_refs),
                }
            )
    return {
        "errors": errors,
        "warnings": warnings,
        "provenance": provenance,
        "duplicates": duplicate_findings,
        "metricConflicts": metric_conflicts,
        "baselineMetricMatches": baseline_metric_matches,
        "missingData": missing_data,
        "rights": rights_counts,
        "records": report_rows,
    }


def ingest_packages(root, schema_path, package_paths):
    schema = read_json(schema_path)
    _check_schema_keywords(schema)
    if len({path.name for path in package_paths}) != len(package_paths):
        raise ValueError("Washington package filenames must be unique within one import batch")
    seen = {}
    seen_metric_values = {}
    prior_package_url = {}
    packages = []
    combined_records = {
        "historicalCandidates": [],
        "stateMetrics": [],
        "opportunityPrograms": [],
    }
    all_errors = []
    all_warnings = []
    all_provenance = []
    all_duplicates = []
    all_missing = []
    total_rights = {"mediaCleared": 0, "linkOnly": 0, "blocked": 0, "unverified": 0}
    all_record_rows = []
    all_metric_conflicts = []
    all_baseline_metric_matches = []
    for package_path in sorted(
        package_paths, key=lambda path: (path.name, path.resolve().as_posix())
    ):
        package_bytes = package_path.read_bytes()
        package_hash = hashlib.sha256(package_bytes).hexdigest()
        batch = json.loads(package_bytes.decode("utf-8"))
        schema_errors = validate_instance(batch, schema)
        package_name = package_path.name
        reconciliation = {
            "errors": [],
            "warnings": [],
            "provenance": [],
            "duplicates": [],
            "metricConflicts": [],
            "baselineMetricMatches": [],
            "missingData": [],
            "rights": dict(total_rights),
            "records": [],
        }
        if not schema_errors:
            reconciliation = _validate_reconciliation(
                batch,
                root,
                package_name,
                package_hash,
                seen,
                seen_metric_values,
                prior_package_url,
            )
        batch_records = batch.get("records", {}) if isinstance(batch, dict) else {}
        packages.append(
            {
                "name": package_name,
                "sha256": package_hash,
                "schemaErrors": schema_errors,
                "recordCount": sum(
                    len(values) for values in batch_records.values()
                )
                if isinstance(batch_records, dict)
                else 0,
                "templateOnly": batch.get("templateOnly")
                if isinstance(batch, dict)
                else None,
                "checkpointReconciliation": {
                    "validated": len(reconciliation["records"]),
                    "errors": len(reconciliation["errors"]),
                },
            }
        )
        all_errors.extend(
            "{}: {}".format(package_name, error)
            for error in schema_errors + reconciliation["errors"]
        )
        all_warnings.extend(
            "{}: {}".format(package_name, warning)
            for warning in reconciliation["warnings"]
        )
        all_provenance.extend(reconciliation["provenance"])
        all_duplicates.extend(reconciliation["duplicates"])
        all_metric_conflicts.extend(reconciliation["metricConflicts"])
        all_baseline_metric_matches.extend(reconciliation["baselineMetricMatches"])
        all_missing.extend(reconciliation["missingData"])
        all_record_rows.extend(reconciliation["records"])
        for key in total_rights:
            total_rights[key] += reconciliation["rights"][key]
        for kind, rows in batch_records.items():
            if not schema_errors:
                duplicate_paths = {
                    finding["record"]
                    for finding in reconciliation["duplicates"]
                }
                for index, row in enumerate(rows):
                    record_path = "records.{}[{}]".format(kind, index)
                    if record_path not in duplicate_paths:
                        combined_records[kind].append(row)

    normalized_records = (
        combined_records
        if not all_errors
        else {
            "historicalCandidates": [],
            "stateMetrics": [],
            "opportunityPrograms": [],
        }
    )
    input_record_count = sum(package["recordCount"] for package in packages)
    status = (
        "blocked"
        if all_errors
        else "empty-template"
        if input_record_count == 0
        else "ready-for-independent-review"
    )
    return {
        "schemaVersion": 1,
        "status": status,
        "packages": packages,
        "recordsStagedForIndependentReview": sum(
            len(records) for records in normalized_records.values()
        ),
        "duplicateRecordCount": len(all_duplicates),
        "checkpointReconciliation": {
            kind: sum(row["collection"] == kind for row in all_record_rows)
            for kind in (
                "historicalCandidates",
                "stateMetrics",
                "opportunityPrograms",
            )
        },
        "sourceProvenance": all_provenance,
        "duplicateFindings": all_duplicates,
        "metricConflicts": all_metric_conflicts,
        "baselineMetricMatches": all_baseline_metric_matches,
        "imageryRights": total_rights,
        "missingData": all_missing,
        "warnings": all_warnings,
        "errors": all_errors,
        "normalizedRecords": normalized_records,
        "note": "This is a local staging report. It does not update ledgers, grant rights, approve evidence, or publish records.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--package", type=Path, action="append")
    group.add_argument("--packages-dir", type=Path)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument(
        "--schema",
        type=Path,
        default=Path(__file__).resolve().parents[1]
        / "research"
        / "washington-import.schema.json",
    )
    parser.add_argument("--report-output", type=Path)
    parser.add_argument("--normalized-output", type=Path)
    args = parser.parse_args()
    package_paths = args.package or sorted(args.packages_dir.glob("*.json"))
    if not package_paths:
        parser.error("no JSON packages found")
    report = ingest_packages(args.root.resolve(), args.schema.resolve(), package_paths)
    serialized = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.report_output:
        args.report_output.parent.mkdir(parents=True, exist_ok=True)
        args.report_output.write_text(serialized, encoding="utf-8")
    else:
        print(serialized, end="")
    if args.normalized_output:
        normalized = {
            "schemaVersion": 1,
            "records": report["normalizedRecords"],
            "note": "Validated staging only; independent review and explicit integration remain required.",
        }
        args.normalized_output.parent.mkdir(parents=True, exist_ok=True)
        args.normalized_output.write_text(
            json.dumps(normalized, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    import sys

    print(
        "Ingestion status: {}; {} package(s); {} records ready; {} duplicate(s).".format(
            report["status"],
            len(report["packages"]),
            report["recordsStagedForIndependentReview"],
            report["duplicateRecordCount"],
        ),
        file=sys.stderr,
    )
    return 0 if report["status"] != "blocked" else 1


if __name__ == "__main__":
    raise SystemExit(main())
