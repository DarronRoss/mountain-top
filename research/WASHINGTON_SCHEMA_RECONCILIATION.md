# Washington JSON schema reconciliation (Sprint 04)

Applies to `research/washington-import.schema.json` and `research/washington-import-template.json`. Schema version stays `1`; every batch that was valid before is still valid.

## Defects found and resolved

| # | Finding | Resolution |
|---|---|---|
| 1 | The `allOf` template-only guard sat inside `properties`, so it was parsed as a property named `allOf`, not a keyword. A batch with `templateOnly: true` **and** records was accepted. | Moved to the schema root. Verified: the old schema accepts such a batch, the new one rejects it (`collection/tests/test_washington.py`). |
| 2 | README says to set `templateOnly: false` when records exist, but `templateOnly: false` with no records was accepted. | Added an `else` branch: a non-template batch needs at least one record. |
| 3 | No provenance link from a record to a retrieval. | Optional `retrieval` block (`sourceId`, `retrievalId`, `sha256`, optional license and terms date) on all three record types. Absent in v1 batches. When present and a store is available, it must match an immutable retrieval row. |

## Inconsistencies deliberately preserved (documented, not tightened)

- `opportunityProgram` does not require `deduplication` although the other two record types do, and its `reviewStatus` enum differs (`operator-verified` instead of `research-reviewed`). Tightening would invalidate previously valid batches, so the gate emits a **warning** instead.
- `deduplication.existingMatch` is self-declared; the gate cross-checks it (see below).

## Checks the schema cannot express (enforced by `collection/mt_collect/washington.py`)

`placeId` and `checkpoint` must agree with `workKey`; the place must be a registered city/state and the year one of the 23 checkpoints; held keys (`25:1850`, plus the template and Sprint 02 queue lists) are refused; `normalizedUrl` must match the source URL; duplicates inside the batch (canonical id or normalized URL), against Sprint 02 queue evidence, and against the collection store must declare `existingMatch` other than `none`; retrieval references must match an immutable retrieval row.

## Acceptance flow

`python3 scripts/collect.py import-washington BATCH.json --dry-run` reports errors and warnings. Without `--dry-run`, an error-free batch is recorded as one retrieval and its records enter the `raw_candidate` lane. This is evidence intake only: no Research, Creative, independent review, integration or deployment gate is implied.

## Noted, not changed

`generatedFromCommit` in the template (`2790416…`) predates the Sprint 02 head; it is informational queue metadata and was left untouched.
