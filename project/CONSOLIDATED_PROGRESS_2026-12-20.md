# Mountain Top consolidated progress report

**Date:** 2026-12-20 · **Working branch:** `integration-deterministic-20261220` · **Review SHA:** `e89bca132e2d67b9d367563d5077c4686082ceec`

## Delivery state

| Area | Evidence | Current blocker |
|---|---|---|
| 575 global checkpoints | `25 × 23 = 575` planned city/year slots; 115 are Wave 1 and 456 are expansion slots | 280 city drafts and 456 expansion positions remain open or unaccepted |
| 50-state framework | 75-place roster × 23 dates; state Census coverage is limited to 150 of 1,150 state positions | 1,000 state positions remain outside this series; no complete household or visual coverage |
| Wave 1 London | 23 draft catalog entries, local browser scripts and hosted browser job available | Independent historical, image-rights, editorial and release acceptance |
| PR #2 | Open at `e89bca132e2d67b9d367563d5077c4686082ceec`; dirty merge state; newest evidence pipeline succeeded | Base reconciliation and human review required |
| PR #3 | Open, clean merge state, daily Census validation passed; collection was skipped in PR/push validation | Owner storage/billing confirmation and merge approval |

## Deterministic checks

Local pass:
- Wave 1 queue/catalog validation
- Global-city contract validation
- Three preview contract tests
- Profile/wealth data validation
- Seven Python tests

Hosted pass:
- [Run 50563537245](https://github.com/DarronRoss/mountain-top/actions/runs/50563537245): profile, global, browser and production-report jobs succeeded.
- [Public-data run 50529960969](https://github.com/DarronRoss/mountain-top/actions/runs/50529960969): validation succeeded; collection intentionally skipped.

## Integration change

The remaining `production-report` workflow job is pinned to `ubuntu-24.04`, matching the other evidence-pipeline jobs and avoiding a host default-image drift.

## Next eligible work

1. Use existing queue receipts and ledgers; do not duplicate an already-registered research task.
2. Continue the first eligible expansion research or independent review item, not a new planning file.
3. Resolve PR #2's dirty merge state through base reconciliation before any merge or deployment.
4. Keep PR #3 unmerged until the owner confirms storage and billing safeguards.

No merge, deployment, publication, paid service, secret access or premium AI job was performed.
