# Combined file review · December 19, 2026

A student should be able to choose a place, keep a second place fixed, and ask what a family could do in the same year. The original opportunity question needs household evidence. A collection image supplies a different kind of evidence. A large population or impressive building does not tell us which route gives an 18-year-old the best chance of independence.

## Boundaries between deliverables

- The [original operating brief](PROFILE_RUNBOOK.md) controls the question and the standards. The [master handoff](../WASHINGTON_MASTER_HANDOFF.md) identifies recovered materials and unresolved archival gaps.
- The source matrix includes the earlier v23 owner-material snapshot at source 3e628212b74c032b49d3b2d89bec95d7998f5954. [All 1,725 keys](ATLAS_MATRIX.md) are tracked separately from the [deployment ledger](global-preview-coverage.json). No owner imagery or private preview files are committed to this branch.
- The combined matrix is a research inventory. Its 711 listed source positions include nearby years, historical estimates, suppression notices and study references. They cannot be credited as new reviewed chapters or deployed content. The v25 owner-private deployment ledger records 319/575 city checkpoints viewable and 256 not viewable.
- All three household lenses are selectable. The 69 London scenario labels come from data/london-chapters.js. Its 1,173 household cells (69 × 17) are null. The area data and wealth bounds do not populate these. The chief editorial gap is still household budgets, choices, constraints and outcomes.

## What was joined

| Input | Use | Guard |
|---|---|---|
| Owner wave1.js and global-starters.js | 115 early-route drafts, 179 expansion entries and 130 local media files across 119 keys | Keep city, source, object date, credit and reuse link together. No new historical or legal approval. Philadelphia 2025 comes from the reviewed local order. |
| [1825 research](global-1825-candidate-ledger.json) | 20 draft sources, route IDs 06–25 | Museum links and dates only where media review is pending. |
| [Philadelphia](handoffs/G25-06-1750-R.md), [New York](handoffs/G25-07-1750-R.md), [New Orleans](handoffs/G25-09-1750-R.md) | Three map references | Map dates differ from 1750. Preserve the distinction between plan, publication and survey. |
| [New York records](../data/legacy-us-context.json) | Six local references at 1800 and 1850 | Mark neighborhood, institution and jurisdiction limits. |
| [Additional series](../data/profile-history.json) | 1,962 numeric fields from 1910–1990 excluding 1950, plus 210 earlier population figures | Preserve historical units, held cells, changing borders and period labels. |

## Source reconciliation

[Demographic Trends in the 20th Century](https://www2.census.gov/prod2/2002pubs/censr-4.pdf), appendix tables 1, 2, 4 and 14A–D. Series columns follow profileCensus.columns in data/evidence.js. Density uses 2000 land area. The eight supplemental decennial dates contain 1,934 state and 28 city values. City changes were compared with differences in Table 4. State total, household and one-person subtotals included DC and excluded Alaska and Hawaii before 1960 for national reconciliation. 247 additional household splits reconcile. Withhold Vermont's 1940 one-person percentage (7,354 of 92,435 conflicts with 8.1%) and Mississippi's 1980 multi-person count (the reported components exceed the total by 24). Return to the page image before changing either.

[A Century of Population Growth](https://www2.census.gov/library/publications/decennial/1900/century-of-growth/1790-1900-century-of-growth-part-1.pdf), Table 1, decennial city estimates and Table 11. The earlier series is partial. Keep only group years passing subtotal checks for colony and regional data. Hold groups with transcription or arithmetic conflicts, combined jurisdictions and Georgia’s partial Table 11 footprint. Philadelphia includes suburbs. Boston figures describe Boston. Early estimates are not comprehensive Indigenous population counts. Locate better jurisdiction-specific evidence before using them in comparisons.

Exact census cards take precedence. The nearest checkpoint can also carry observations up to twelve years away in separately dated disclosures. Never average them to invent a midpoint. Historical area and city series do not establish family position. A held, blocked or gap-not-ready entry cannot populate the source index. São Paulo 1475 remains open.

## Reproduce privately

Run from the QA checkout with a trusted, separately authorized local copy of v23. Keep the generated file outside both checkouts. The exporter refuses to replace a file.

    node scripts/check-profile-data.mjs
    node scripts/atlas-inventory.mjs
    node scripts/pack-private-profiles.mjs /path/to/private/dist /outside/both/Mountaintop-Atlas.html

For the browser test serve the exported file as profiles.html next to a copy of scripts/check-profiles.html in a private test directory. Use check-profiles.html?bundle=1&w=390 and repeat at 1440 and 1920. Check matrix navigation, exact year, year change, source isolation, credits, decoding, keyboard focus, place swap, lens and layout. The static matrix uses the v23 source keys and explicitly recorded additions. Refresh those inputs and reconcile each key when the version changes. Do not advance the deployed ledger because this file exists.

Final export SHA-256 8f90438830bf418bce0a654fa2fd8b34ea07a5fbd7303eb0d10875da1641fb3a.

## Next handoff

Research should prioritize the 249 unlisted city positions and 765 unlisted state positions, plus family data even where a source exists. Creative should verify date, subject, rights and caption for existing media before filling 456 city and 1,150 state visual gaps. Independent Review checks each exact claim, context label, rights record and any new household attribution. Progress regenerates the same matrix, checks both builds and reports failures separately. Preserve the original city release gate, existing schedules, PR #2, audience and budget.
