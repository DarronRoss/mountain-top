# Open-evidence collection infrastructure (Sprint 04)

Deterministic, dependency-free (Python 3.11+ stdlib) framework for collecting open evidence into a **raw-candidate** lane. It never publishes, merges, deploys, schedules itself, or spends money. AI is not used for routine collection; it is reserved for interpretation and complex evidence review at later stages.

## Layout

| Path | Purpose |
|---|---|
| `collection/registry/sources.json` | Source registry (configuration). Every source ships **disabled**. |
| `collection/registry/source-registry.schema.json` | Registry schema, validated on every load. |
| `collection/mt_collect/` | Framework: `registry`, `net` (rate limit, allowlisted HTTPS), `parsers` (JSON/CSV/pipe/XML/PDF + museum mapping), `pipeline`, `store`, `stages`, `health`, `washington`. |
| `scripts/collect.py` | CLI. |
| `collection/tests/` | Offline tests (no network). Run by `scripts/verify-offline.sh`. |

State lives outside the repository: `$MOUNTAIN_TOP_COLLECTION_DIR` or `~/.cache/mountain-top/collection` (SQLite plus a content-addressed `objects/` store). Nothing generated is committed.

## Adding a source

Copy an entry in `sources.json`. Supported `kind`: `public-api`, `static-file`, `bulk-download`, `museum-api`; `format`: `json`, `csv`, `pipe-delimited`, `xml`, `pdf`. Per source you set allowed hosts, optional credential **environment variable name** (never the secret), rate limit (`minIntervalSeconds`), retry cap (`maxAttempts` ≤ 5), `maxBytes`, refresh interval, stale threshold, expected columns/required fields/record schema, museum field mapping, and declared coverage (`all-cities`, `all-states`, or two-digit registry place ids × years).

A source can be set `enabled: true` only when a human has recorded `rights.termsUrl`, `rights.termsCheckedOn` and a verified `rights.status`; the loader rejects anything else. The shipped rate limits are conservative collector defaults, **not** published provider limits, and the non-Census entries were written without network access: confirm URLs, fields, terms and limits against provider documentation before enabling.

## Collection behaviour

`python3 scripts/collect.py collect [--source ID] [--force] [--allow-bulk]`

- Gates, in order: enabled → bulk authorisation → circuit breaker → refresh interval (cache) → robots.txt (`respect` sources; fails closed) → credential present.
- HTTPS only; host and every redirect must be in `allowedHosts`; streaming hard byte cap.
- Per-source minimum request interval; bounded retries with exponential backoff or `Retry-After`; only 408/425/429/5xx and network errors are retried. After `circuitBreakerFailures` consecutive failures the source is paused for `circuitCooldownHours`.
- Incremental refresh: `If-None-Match`/`If-Modified-Since`, payload hash comparison, per-record content hash. Unchanged records are not rewritten; a changed record becomes a new immutable version and **drops back to `raw_candidate`**, so prior review cannot silently apply to new content.
- Schema validation before anything is ingested: expected columns, required fields, minimum/maximum records, duplicate ids, optional JSON Schema per record; HTML error pages and XML with DOCTYPE/entities are refused. A failed validation ingests nothing.
- Duplicate detection: canonical URL (lower-case host, no fragment/tracking/default port, sorted query) or institution+accession, across sources (`duplicate_groups`).
- Provenance and rights: each retrieval row records URL, time, outcome, HTTP status, SHA-256, size, ETag, registry hash, license id, rights status and terms-checked date. Retrieval, record-version and stage-ledger rows are append-only (SQLite triggers). Raw bodies are written (once, read-only) **only** if `rights.storagePermitted`; otherwise only the hash and metadata are kept. Item-level rights never inherit from the source: items default to `unverified`/`link-only`, and `public-domain` is recorded only when the item flag **and** an open source license agree. Display is always `link-only` until a human clears media.

## Evidence lanes

`raw_candidate → verified_research → creative_review → independent_approval → deployment`

The collector writes only `raw_candidate`. `python3 scripts/collect.py promote KEY STAGE --actor NAME --kind human|ai|script --receipt REF` moves a record one step, records it in the ledger, and enforces: no skipped stages; scripts cannot promote; AI may assist research and creative review but **not** independent approval or deployment; independent approval must come from someone who did neither research nor creative review; verified research needs a `CC:YYYY` work key; held keys (`25:1850`) cannot move; deployment needs a human approval reference and **only records the decision** — it triggers nothing.

## Source health dashboard

`python3 scripts/collect.py health --html /tmp/source-health.html --json /tmp/source-health.json`

Static, self-contained, no scripts or external requests. Shows per source: accessibility (`ok`, `failing`, `circuit-open`, `never-retrieved`, `credential-missing`, `disabled`), last attempt/success, failed connections (total, 30 days, consecutive), stale source and stale records, rights status/license/terms age/flags; evidence-lane counts; duplicate groups; and coverage matrices for all 25 cities and 50 states × 23 checkpoints (records / enabled-source declared / disabled-source registered / none). Coverage counts raw candidates only; it is not verification or acceptance.

## Washington imports

See `research/WASHINGTON_SCHEMA_RECONCILIATION.md`. `python3 scripts/collect.py import-washington BATCH.json [--dry-run]` validates before any record is accepted.

## Known limitations

- Pagination and multi-request sources are not modelled; one URL per source (use several registry entries).
- Parsers hold the payload in memory; the Met bulk entry needs several GB free.
- PDFs are hashed, not parsed.
- No provider terms or limits were verified (no network access in the build environment); no source is enabled.
