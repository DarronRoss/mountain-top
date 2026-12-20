# December 20 | Coverage by evidence dimension

The [local checkpoint dashboard](CONSOLIDATED_PROGRESS_2026-12-20.md) generates one row for each of the 575 city and 1,150 state checkpoints. The JSON/Markdown output stays local because it contains owner-private deployment status.

| Dimension | Cities | States | Meaning |
|---|---:|---:|---|
| Planned checkpoints | 575 | 1,150 | 25 × 23 cities and 50 × 23 states |
| Listed source positions | 326 | 385 | Inventory markers only; no independent source verification implied |
| Packaged images | 119 | 0 | Does not establish rights clearance or historical fit |
| Historical Q receipts | 1 PASS | 0 | PASS applies only to its bounded receipt; no release acceptance |
| Integration I receipts | 1 | 0 | Exact role receipt count, distinct from deployment |
| Checkpoint-level tests | 0 tracked | 0 tracked | Existing suite tests contracts/flows, not every content record |
| v25 deployment keys | 319 viewable | Not tracked | 256 city keys not viewable; no state deployment ledger |

## Deduplication and queues

The canonical roster has zero duplicate checkpoint keys. The candidate pipeline found 456 raw rows and 436 unique evidence records: 20 exact copies were deduplicated and no work key had multiple distinct evidence records. The deterministic queues separate unrepresented sources, 185 candidate-backed keys awaiting review, one held lead, imagery, historical validation, implementation, checkpoint tests and city deployment gaps. Existing candidate-backed work routes to review rather than fresh research.

## Highest-value next assignments

1. Review the existing 1825 source candidates independently; the deployed drafts do not constitute independent acceptance.
2. Move the existing Philadelphia, New York City and New Orleans 1750 research receipts through Creative and Q review.
3. Use packets 18 and 22 for the 765 state positions without listed sources and all 1,150 positions without packaged imagery; continue with the existing Michigan pilot.
4. Assign city research only from the generated `missingSourceWithoutIndexedCandidate` queue and verify every assignment against exact deployment keys.

All historical accuracy, source availability, image rights, implementation, automated tests and deployment remain separate gates. The 319/575 private viewable drafts are not public release approval.
