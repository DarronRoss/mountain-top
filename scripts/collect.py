"""Command-line entry point for the open-evidence collection framework.

Examples (run from the repository root):
  python3 scripts/collect.py validate-registry
  python3 scripts/collect.py collect --source census-acs1-median-gross-rent-2025
  python3 scripts/collect.py health --html /tmp/source-health.html --json /tmp/source-health.json
  python3 scripts/collect.py import-washington research/washington-import-template.json --dry-run
  python3 scripts/collect.py promote RECORD_KEY verified_research --actor alice --kind human --receipt project/handoffs/x.md

Nothing here schedules itself, publishes, merges or deploys.
"""

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "collection"))

from mt_collect import health, stages, washington  # noqa: E402
from mt_collect.pipeline import Collector  # noqa: E402
from mt_collect.registry import DEFAULT_REGISTRY, REPO_ROOT, RegistryError, load_registry  # noqa: E402
from mt_collect.store import Store  # noqa: E402


def default_store_dir():
    return os.environ.get("MOUNTAIN_TOP_COLLECTION_DIR") or str(Path.home() / ".cache" / "mountain-top" / "collection")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--store", default=None, help="state directory (default: $MOUNTAIN_TOP_COLLECTION_DIR or ~/.cache/mountain-top/collection)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate-registry")
    collect = sub.add_parser("collect")
    collect.add_argument("--source", action="append", help="source id (repeatable); default all enabled")
    collect.add_argument("--force", action="store_true", help="ignore the refresh interval (rate limits and circuit breaker still apply)")
    collect.add_argument("--allow-bulk", action="store_true", help="authorise bulk-download sources")
    report = sub.add_parser("health")
    report.add_argument("--html", type=Path)
    report.add_argument("--json", type=Path)
    imp = sub.add_parser("import-washington")
    imp.add_argument("batch", type=Path)
    imp.add_argument("--dry-run", action="store_true")
    prom = sub.add_parser("promote")
    prom.add_argument("record_key")
    prom.add_argument("stage", choices=stages.STAGES[1:])
    prom.add_argument("--actor", required=True)
    prom.add_argument("--kind", required=True, choices=sorted(stages.ACTOR_KINDS))
    prom.add_argument("--receipt", required=True)
    prom.add_argument("--ai-assisted", action="store_true")
    prom.add_argument("--human-approval-ref")
    args = parser.parse_args(argv)

    try:
        registry = load_registry(args.registry)
    except RegistryError as error:
        print("FAIL: {}".format(error), file=sys.stderr)
        return 2
    if args.command == "validate-registry":
        enabled = sum(s["enabled"] for s in registry["sources"])
        print("PASS: {} sources ({} enabled)".format(len(registry["sources"]), enabled))
        return 0

    store = Store(args.store or default_store_dir())
    geography = health.load_geography(REPO_ROOT)
    try:
        if args.command == "collect":
            collector = Collector(registry, store, allow_bulk=args.allow_bulk)
            results = collector.collect_all(only=set(args.source) if args.source else None, force=args.force)
            print(json.dumps(results, indent=2, sort_keys=True))
            return 1 if any(r["outcome"].startswith(("http-", "network", "invalid", "too-large", "blocked", "robots")) for r in results) else 0
        if args.command == "health":
            data = health.build_health(registry, store, geography)
            if args.json:
                args.json.parent.mkdir(parents=True, exist_ok=True)
                args.json.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            if args.html:
                args.html.parent.mkdir(parents=True, exist_ok=True)
                args.html.write_text(health.render_html(data), encoding="utf-8")
            print(json.dumps(data["summary"], indent=2, sort_keys=True))
            return 0
        if args.command == "import-washington":
            raw = args.batch.read_bytes()
            batch = json.loads(raw)
            if args.dry_run:
                result = washington.validate_batch(batch, geography, store)
                print(json.dumps(result, indent=2))
                return 1 if result["errors"] else 0
            print(json.dumps(washington.import_batch(store, batch, raw, geography, label=args.batch.name), indent=2))
            return 0
        if args.command == "promote":
            print(json.dumps(stages.promote(store, args.record_key, args.stage, args.actor, args.kind, args.receipt,
                                            args.ai_assisted, args.human_approval_ref)))
            return 0
    except (ValueError, KeyError) as error:
        print("FAIL: {}".format(error), file=sys.stderr)
        return 1
    finally:
        store.close()


if __name__ == "__main__":
    sys.exit(main())
