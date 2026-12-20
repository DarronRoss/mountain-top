# Mountaintop delivery packets

December 19, 2026 · QA only · Sponsor update: continue all 575 city checkpoints **and build the private U.S. opportunity prototype in parallel**. The earlier city-first restriction no longer blocks state data, research, or private prototype work. Preserve independent historical review, release gates, existing access, PR #2, and zero extra spend. No public release or new app. Historical atlas and contemporary opportunity planner remain separate modes of the same project.

## Exact backlog and routing

At hosted private v25, the exact [deployment ledger](global-preview-coverage.json) has 319 of 575 city checkpoints viewable and 256 not viewable; these are drafts, not historical approvals. The [combined file](ATLAS_RECONCILIATION.md) lists 326 city and 385 state source positions and 119 packaged city images, not hosted progress. State checkpoints have no deployment ledger. Historical validation, implementation receipts, testing, profiles, comparable metrics and rights-cleared visuals have separate denominators. Before claiming a packet, run the [checkpoint dashboard](GLOBAL_CITIES_OPERATING_PLAN.md), rerun `node scripts/check-global-preview.mjs --shard <range>`, and check [candidate ledgers and role receipts](GLOBAL_CITIES_OPERATING_PLAN.md). Packet scopes below are planning shards, not the current unassigned queue.

| Packet | Owner lane | Boundaries and first deliverable | Original planning scope |
| --- | --- | --- | ---: |
| 01 | City research A | IDs 06–10, 1500–1575; jurisdiction and archive leads | 20 keys |
| 02 | City research A | IDs 06–10, 1600–1675; period locality and historic boundaries | 20 keys |
| 03 | City research A | IDs 06–10, 1700–1775; promote existing 1750 receipts before new searches | 19 keys |
| 04 | City research A | IDs 06–10, 1800–1825; verify staged 1825 and any 1800 preview data | 10 keys |
| 05 | City research B | IDs 11–15, 1500–1575; municipal/national collection leads | 20 keys |
| 06 | City research B | IDs 11–15, 1600–1675; exact geography and evidence dates | 20 keys |
| 07 | City research B | IDs 11–15, 1700–1775; preindustrial living conditions and rights | 20 keys |
| 08 | City research B | IDs 11–15, 1800–1825; verify staged 1825 and source visual rights | 10 keys |
| 09 | City research C | IDs 16–20, 1500–1575; periods and historical jurisdictions | 19 keys |
| 10 | City research C | IDs 16–20, 1600–1675; local collections and period-language labels | 20 keys |
| 11 | City research C | IDs 16–20, 1700–1775; matched thematic, not forced numeric, comparisons | 20 keys |
| 12 | City research C | IDs 16–20, 1800–1825; verify staged 1825 and source visual rights | 10 keys |
| 13 | City research D | IDs 21–25, 1500–1575; Indigenous/local authority, historical place | 19 keys |
| 14 | City research D | IDs 21–25, 1600–1675; locality and source authorship | 20 keys |
| 15 | City research D | IDs 21–25, 1700–1775; rights and whose observations survive | 20 keys |
| 16 | City research D | IDs 21–25, 1800–1825; verify staged 1825 and actual dating | 10 keys |
| 17 | Hard cases / archival research | 18:1475 Mumbai, 23:1475 São Paulo, 25:1850 Kinshasa; period-local corroboration or explicit hold | 3 keys |
| 18 | U.S. baseline / data | 50 state-FIPS joins and selected comparable metro series; ACS/BLS, periods, denominator, MOE | 50 state anchors; metros separate |
| 19 | U.S. household budget / data | Housing, wages, taxes and basic needs; statute/report versions, assumptions and allowed geographies | 1 starting-household template and pilot pairs |
| 20 | U.S. program research | Official benefit/program links and applicable geography, dates, conditions, access caveats | Michigan pilot; reusable schema across 50 |
| 21 | U.S. education/workforce research | Official institution, workforce and training sources; geography and reporting period | Michigan pilot; comparable institution cards |
| 22 | U.S. historical archive research | Audit 385 existing source-position claims against actual years; verify first state checkpoint image/provenance pilot | 1,150 eligible positions, one pilot first |
| 23 | Benchmark methodology / research | Distinguish household net wealth, disposable income and global income or consumption benchmarks; rank only when a matched distribution is available | Separate US, state, and global methodology cards |
| 24 | Progress / Engineering (single integrator) | Same-app private map and textual selector, paired state/metro panels, explainable filters, source flyout, keyboard/reduced-motion/TV QA | 1 accessible private vertical slice |
| 25 | Independent Review | Test claim/source/rights, correct city/date IDs, data isolation and exact UI revision; reconcile stage counts | Per-batch review; one reference receipt |

Packets 01–17 are historical routing shards; their original counts do not equal current missing keys. Claim no more than five currently unassigned keys at a time. The 20 existing [1825 candidates](global-1825-candidate-ledger.json) are inside packets 04/08/12/16, not 20 extra keys. At 1750 check `G25-06-1750-R`, `G25-07-1750-R`, and `G25-09-1750-R` before any duplicate research. Reserve keys before discovery; keep a held key held unless new evidence meets the gate.

## Capacity and execution

1. Use the four existing scheduled roles, the existing continuation, and bounded temporary workers. Treat these as 25 packets, not 25 standing automations. The current team can use six concurrent workers plus a coordinator; reprioritize ready work as slots free. No new subscriptions, premium Copilot jobs, or parallel writers to the same app/data/coverage file.
2. First dispatch independent authority review of the staged 1825 sources, then continue 1800 and the early difficult keys. On the U.S. lane run data, program and methodology research in parallel and give the single UI integrator a Michigan-first prototype with neutral placeholder states for not-yet-available data. Reuse the data contract across the country.
3. Research must attach a primary/institutional record, exact locator, dates, historical/current boundaries, supported claim and explicit limits. For consequential causal or interpretation claims seek independent corroboration or preserve the disagreement. Numerical comparisons require same statistic, period, unit, population, boundary, price basis and denominator; report uncertainty and missing/suppressed separately. No wealth P10 inferred from poverty, wages or occupation. “2027” describes an experience or scenario, never a claim that results were already observed.
4. Creative verifies accession, creator, actual date, item-level rights, credit, asset and alt text. Link only if actual image rights or quality are unresolved. Independent Review verifies the exact artifact or revision and never signs its own work. Use the [profile runbook](PROFILE_RUNBOOK.md) for evidence, accessibility and household design requirements.
5. One Progress integrator batches accepted changes, tests real view and source drawers at phone/desktop/TV layouts, and only updates hosted city counts on verified private versions. GitHub checks are reads-only validation, not deployment: run `node scripts/check-global-cities.mjs`, `node --test scripts/check-global-preview.test.mjs`, and `node scripts/check-profile-data.mjs` for the combined scope. The current Actions workflow does not run the profile-data checker; record it separately unless that workflow is independently changed and reverified. Check the exact SHA and review receipt. User approval still controls any public release.

A same-day milestone is staged evidence reviewed into publishable batches and a private U.S. flow demonstrable end-to-end, not completion of all archival evidence, every visual right, all localized benefits or every household estimate. Track metrics by available, staged, source-verified, rights-cleared, displayed/tested, and historically accepted. Distinguish unresolved, not comparable, and no observed series; never fill blanks with guesses.
