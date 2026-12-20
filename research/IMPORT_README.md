# Washington research import

`washington-import-template.json` is an intentionally empty import envelope. Its `priorityTargets` are queue metadata, not evidence. Populate `records` only after external source work; set `templateOnly` to `false` when the batch contains records. The companion JSON Schema defines required fields and keeps a template-only batch empty.

## Queue and deduplication

- Regenerate the local checkpoint dashboard using the command in `project/GLOBAL_CITIES_OPERATING_PLAN.md`. Take current city-year work only from `gapQueues.candidateReview` or `gapQueues.sourceResearch`; do not copy old target counts as current.
- The candidate-review queue is a backlog of keys needing work, not a claim that every key is ready for Q. Read the exact R/C/Q receipts and take the next eligible role; held evidence stays excluded.
- Before adding a source, search the existing candidate ledgers and role receipts. Normalize the canonical URL and capture the institution's item/catalog ID. Use `scripts/source-batch.py` and `scripts/production_report.py` for content-hash deduplication. Collapse exact duplicate copies, but retain distinct sources for one work key.
- Keep held keys out of new assignments. The template's held-key entry is a guard, not a research claim.

From the repository root, the local source index can be reproduced without network access:

```sh
python3 scripts/source-batch.py --incremental --state-db /tmp/mountain-top-pipeline.sqlite3 --output /tmp/mountain-top-candidates.jsonl --summary-output /tmp/mountain-top-source-summary.json
python3 scripts/production_report.py --db /tmp/mountain-top-pipeline.sqlite3 --json-output /tmp/mountain-top-report.json --backlog-output /tmp/mountain-top-backlog.json --candidate-index-output /tmp/mountain-top-candidate-index.json
```

The candidate index joins each canonical work key to source paths, record hashes and retained evidence. It is an index, not independent review or source verification.

For an evidence-mapped queue, join each `gapQueues.candidateReview` key to candidate-index rows whose `workKeys` contains that exact key; preserve `recordHash`, `sourcePaths`, date, title, URL, claim and limits. Do not join by city label alone.

## Evidence requirements

- Historical records need the exact `CC:YYYY` key, historical geography, source title/institution, item URL and locator, actual record date, checked date, claim, limits, and topic. A nearby-period artifact must not be presented as an exact-year observation.
- Rights are item-specific. Default to `unverified` and `link-only`; record the exact rights/advisory URL, credit, license and asset URL only when checked. Never infer reuse permission from public access.
- State metrics need FIPS, geography/boundary vintage, population and denominator, metric/unit, observation period, source table or item locator, method, uncertainty and limitations. Preserve nulls and their reasons. Do not infer a state P10 from a national aggregate.
- Opportunity-program records need the official operator, current check date, service geography, eligibility caveats and source URLs. A directory listing is not a confirmed opening, award or eligibility decision. Use no personal data.

An import is evidence intake, not a role receipt or acceptance. Preserve Research → Creative → Independent Review → Progress gates; no Q approval, integration, deployment or publication is implied.

Sprint 04: validate every batch with `python3 scripts/collect.py import-washington BATCH.json --dry-run` before accepting it; see [WASHINGTON_SCHEMA_RECONCILIATION.md](WASHINGTON_SCHEMA_RECONCILIATION.md) and [../collection/README.md](../collection/README.md).
