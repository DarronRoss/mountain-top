# Mountain Top consolidated progress report

**Date:** 2026-12-20 · **Working branch:** `sprint01-engineering-20261220`

**Local integration commit:** `92b50f8e127ad45585cd57c3913bb9a689ca7b38` (two-parent commit on this working branch; no GitHub PR merge or push)

## Delivery state

| Area | Evidence | Current blocker |
|---|---|---|
| 575 global checkpoints | `25 × 23 = 575`; v25 deployment ledger has 319 viewable and 256 not viewable | 249 city checkpoint source positions are blank in the combined source matrix; 456 have no packaged image |
| 50-state framework | `50 × 23 = 1,150`; source matrix lists 385 positions | 765 state positions lack listed sources; no state imagery or state deployment is tracked |
| Historical review | Exact G25 Q handoffs are counted separately | Only one Q receipt exists; its PASS is bounded and not a release approval |
| Implementation/testing | G25 I receipts and automated suite results are separate | One I receipt; tests are not mapped to individual historical checkpoints |
| PR #2 | Open at `e89bca132e2d67b9d367563d5077c4686082ceec`; four documentation conflicts reproduced and locally resolved | Merge-resolution branch is local only; no push or approval |
| PR #3 | Open, clean merge state, daily Census validation passed; collection was skipped in PR/push validation | Owner storage/billing confirmation and merge approval |

## Dashboard snapshot

Source inventory: cities 326/575 with sources and 119 packaged images; states 385/1,150 with sources and zero packaged images. The city deployment ledger is v25: 319 viewable, 256 not viewable. Seven source-listed city keys are not in the deployment ledger; no deployed city key is missing a source marker. A total of 1,606 positions have no packaged image (456 city and 1,150 state).

The source-research queue contains 1,011 missing-source keys without indexed candidate evidence; 185 candidate-backed keys lack a Q receipt, and one held lead stays out of assignment. The dashboard identifies 592 source-listed positions without packaged imagery, 1,724 keys without a passing Q receipt, one I receipt, and no checkpoint-specific test registry. Candidate deduplication found 456 raw records, 436 unique records, 20 exact copies, zero duplicate backlog keys, and zero work keys with multiple distinct evidence records.

The private outputs are [`mountain-top-checkpoints.md`](file:///tmp/mountain-top-checkpoints.md) and [`mountain-top-checkpoints.json`](file:///tmp/mountain-top-checkpoints.json). They contain all 1,725 keys and are not tracked or published.

## PR #2 conflict resolution

The PR head conflicts with current `main` in `.github/copilot-instructions.md`, `AGENTS.md`, `EXECUTION.md`, and `WASHINGTON_MASTER_HANDOFF.md`. The local sprint branch preserves the PR-specific routing and execution history while retaining the main-branch instructions and handoff. No application or data conflict was found. The resolution is local only; PR #2 remains remotely dirty until an approved push/update.

## PR #3 cost assessment

The proposed daily collector has a five-minute job cap, equivalent to at most 150 standard Linux runner minutes in a 30-day month, with each manual run adding up to five minutes. It uses no AI/model calls, secrets, paid service, or application promotion. The PR reports a 20 MiB cache/artifact cap and seven-day artifact retention. Public-repository standard runners are expected to incur no incremental compute charge, but account-level storage/overage settings are not visible; owner confirmation is still required. The schedule is not active until an approved merge to `main`.

## Deterministic checks

Local pass:
- Wave 1 queue/catalog validation
- Global-city contract validation
- Three preview contract tests
- Profile/wealth data validation
- Eleven Python tests, including four dashboard cases
- Dashboard integrity: 1,725 unique rows; two generated JSON files compared byte-for-byte identical

Hosted pass:
- [Run 50563537245](https://github.com/DarronRoss/mountain-top/actions/runs/50563537245) at PR head `e89bca132e2d67b9d367563d5077c4686082ceec`: profile, global, browser and production-report jobs succeeded; sprint changes do not modify UI code.
- [Public-data run 50529960969](https://github.com/DarronRoss/mountain-top/actions/runs/50529960969): validation succeeded; collection intentionally skipped.

## Integration changes

The remaining `production-report` workflow job is pinned to `ubuntu-24.04`, matching the other evidence-pipeline jobs and avoiding a host default-image drift. The dashboard remains local because existing public Actions reports deliberately exclude owner-private deployment status.

## Next eligible work

1. Use existing queue receipts and ledgers; do not duplicate an already-registered research task.
2. Independently review staged 1825 candidates; advance the Philadelphia, New York City, and New Orleans 1750 research receipts through Creative and Q.
3. Use packets 18/22 and the existing Michigan pilot for state source/visual gaps; assign city research only from the generated candidate-free queue.
4. Resolve PR #2's remote dirty state by approved push only after review; no push is performed in this sprint.
5. Keep PR #3 unmerged until the owner confirms storage and billing safeguards.

No GitHub PR merge, deployment, publication, paid service, secret access or premium AI job was performed.
