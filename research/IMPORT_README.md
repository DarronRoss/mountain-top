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

## Validate and stage Washington packages

```sh
python3 scripts/ingest_washington.py --packages-dir /path/to/washington-packages --report-output /tmp/washington-ingestion-report.json --normalized-output /tmp/washington-normalized.json
```

The importer validates against `washington-import.schema.json` with the Python standard library (no package install), reconciles exact city IDs/years and state FIPS/names against the checked-in rosters, checks source links against the existing candidate index and program catalog, and emits package hashes, record hashes, citations, rights status, duplicate matches, and explicit null-value reasons. `duplicateOf` references use `sha256:<existing record hash>`, `program-id:<id>`, or `package:<filename>#records.<collection>[<index>]`. Same-URL reuse across different checkpoints is flagged for human date/scope review; exact key/source duplicates are excluded from normalized output.

`ready-for-independent-review` means schema and roster checks passed, not research acceptance or rights clearance. `blocked` emits no normalized records. The importer never updates candidate ledgers, program data, deployment records, or the app. A reviewer must resolve warnings and approve records before a separate integration task.

Run `python3 -m unittest discover -s scripts -p 'test_*.py'` for the offline ingestion, deduplication, and dashboard contract tests.

## Private visual dashboard

Run `python3 scripts/private_dashboard.py --output /tmp/mountain-top-private-dashboard.html`. The offline HTML covers 25 cities × 23 checkpoints and 50 states × 23 checkpoints, shows independent route-level percentages and timeline heatmaps, and separates candidate/source queues, Q receipts, implementation, tests, imagery, rights, and private deployment. Keep the output on a trusted local device; it includes owner-private deployment status.

## Evidence requirements

- Historical records need the exact `PP:YYYY` key, where `PP` is the canonical two-digit city or state registry ID (not state FIPS), historical geography, source title/institution, item URL and locator, actual record date, checked date, claim, limits, and topic. A nearby-period artifact must not be presented as an exact-year observation.
- Rights are item-specific. Default to `unverified` and `link-only`; record the exact rights/advisory URL, credit, license and asset URL only when checked. Never infer reuse permission from public access.
- State metrics need FIPS, geography/boundary vintage, population and denominator, metric/unit, observation period, source table or item locator, method, uncertainty and limitations. Preserve nulls and their reasons. Do not infer a state P10 from a national aggregate.
- Opportunity-program records need the official operator, current check date, service geography, eligibility caveats and source URLs. A directory listing is not a confirmed opening, award or eligibility decision. Use no personal data.

An import is evidence intake, not a role receipt or acceptance. Preserve Research → Creative → Independent Review → Progress gates; no Q approval, integration, deployment or publication is implied.
