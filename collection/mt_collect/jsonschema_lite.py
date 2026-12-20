"""Dependency-free validator for the JSON Schema 2020-12 subset used by repository schemas.

Supported: type, enum, const, required, properties, additionalProperties, items, minItems,
maxItems, uniqueItems, minLength, pattern, minimum, maximum, $ref (local), allOf, anyOf,
if/then/else and the uri/date formats (asserted, unlike the standard default).
"""

import re
from datetime import date
from urllib.parse import urlparse

_TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "boolean": lambda v: isinstance(v, bool),
    "null": lambda v: v is None,
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
}


def _resolve(root, ref):
    if not ref.startswith("#/"):
        raise ValueError("Only local $ref values are supported: " + ref)
    node = root
    for part in ref[2:].split("/"):
        node = node[part.replace("~1", "/").replace("~0", "~")]
    return node


def _format_ok(name, value):
    if name == "uri":
        parsed = urlparse(value)
        return bool(parsed.scheme and parsed.netloc)
    if name == "date":
        try:
            date.fromisoformat(value)
            return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", value))
        except ValueError:
            return False
    return True


def errors(instance, schema, root=None, path="$"):
    """Return a list of 'path: message' strings; empty means valid."""
    root = schema if root is None else root
    found = []
    if "$ref" in schema:
        found += errors(instance, _resolve(root, schema["$ref"]), root, path)
    if "type" in schema:
        allowed = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_TYPES[name](instance) for name in allowed):
            return found + ["{}: expected {}".format(path, "|".join(allowed))]
    if "const" in schema and instance != schema["const"]:
        found.append("{}: must equal {!r}".format(path, schema["const"]))
    if "enum" in schema and instance not in schema["enum"]:
        found.append("{}: must be one of {}".format(path, schema["enum"]))
    if isinstance(instance, str):
        if len(instance) < schema.get("minLength", 0):
            found.append("{}: shorter than {}".format(path, schema["minLength"]))
        if "pattern" in schema and not re.search(schema["pattern"], instance):
            found.append("{}: does not match {}".format(path, schema["pattern"]))
        if "format" in schema and not _format_ok(schema["format"], instance):
            found.append("{}: not a valid {}".format(path, schema["format"]))
    if _TYPES["number"](instance):
        if "minimum" in schema and instance < schema["minimum"]:
            found.append("{}: below minimum {}".format(path, schema["minimum"]))
        if "maximum" in schema and instance > schema["maximum"]:
            found.append("{}: above maximum {}".format(path, schema["maximum"]))
    if isinstance(instance, list):
        if len(instance) < schema.get("minItems", 0):
            found.append("{}: fewer than {} items".format(path, schema["minItems"]))
        if "maxItems" in schema and len(instance) > schema["maxItems"]:
            found.append("{}: more than {} items".format(path, schema["maxItems"]))
        if schema.get("uniqueItems"):
            seen = []
            for item in instance:
                if item in seen:
                    found.append("{}: items are not unique".format(path))
                    break
                seen.append(item)
        if "items" in schema:
            for index, item in enumerate(instance):
                found += errors(item, schema["items"], root, "{}[{}]".format(path, index))
    if isinstance(instance, dict):
        properties = schema.get("properties", {})
        for name in schema.get("required", []):
            if name not in instance:
                found.append("{}: missing required '{}'".format(path, name))
        for name, value in instance.items():
            if name in properties:
                found += errors(value, properties[name], root, "{}.{}".format(path, name))
            elif schema.get("additionalProperties") is False:
                found.append("{}: unexpected property '{}'".format(path, name))
            elif isinstance(schema.get("additionalProperties"), dict):
                found += errors(value, schema["additionalProperties"], root, "{}.{}".format(path, name))
    for sub in schema.get("allOf", []):
        found += errors(instance, sub, root, path)
    if "anyOf" in schema and not any(not errors(instance, sub, root, path) for sub in schema["anyOf"]):
        found.append("{}: matches none of the anyOf alternatives".format(path))
    if "if" in schema:
        if not errors(instance, schema["if"], root, path):
            if "then" in schema:
                found += errors(instance, schema["then"], root, path)
        elif "else" in schema:
            found += errors(instance, schema["else"], root, path)
    return found


def validate(instance, schema):
    problems = errors(instance, schema)
    if problems:
        raise ValueError("; ".join(problems[:20]))
