# Mountain Top — execution control
Updated 2026-12-10 Eastern · sponsor direction: American-first, simple UI, fact cards with evidence flyouts, continue sequentially · $0 external spend.

## Authoritative build
- Public application: https://darronross.github.io/mountain-top/carousel.html
- Source: `carousel.html` on the default branch.
- Canonical numeric evidence: `data/evidence.js` (56 source-checked observations at initialization). Each numeric observation identifies geography, year, population, group, metric, unit, source and locator. Expand this schema to include boundary/version, review and license details; do not represent the initial registry as full charter compliance.
- Existing `index.html`, `experience.html` and separate offline V0.33/V0.34 artifacts are preserved as archives/research inputs. Do not create a competing application. Recover relevant SQLite and tests if accessible and reconcile their records into the canonical registry; do not overwrite valid records with provisional numbers.
- Scope: 1400–2025 in 25-year steps, 2026 epilogue. American default; optional two-country comparison. The old charter's 1475 start and scheduled offline start are superseded for the public pilot. Use existing lightweight HTML/JS until the UX is accepted; avoid framework migration as an end in itself.

## Ordered workstream gates
| ID | Gate | Current status | Next action / exit evidence |
|---|---|---|---|
| P0.1 | One authoritative build | Canonical target selected | All new work uses carousel.html; link archives, recover prior assets without destructive changes |
| P0.2 | One authoritative evidence model | Initial registry created and consumed by app | Move legacy historical records into reviewed manifests; reconcile SQLite/workbook/CSV, validation and source coverage |
| P1.1 | American visual pilot | Pending | Choose one documented US household or explicitly labeled context scene, confirm date/location/class scope and asset rights; no invented faces or attire |
| P1.2 | Headline cards | Partial | BLS group comparison and OECD wages source-checked; complete pilot wages, housing, daily life, leadership, health, education, technology, rights with dated evidence; hide missing values without pretending complete |
| P1.3 | Complete click path | Code tests passed; device QA pending | Test year, class, fact, more, optional compare, back/close, keyboard, images, reduced motion; 375/390px mobile, desktop and 1920px TV viewport; actual browser screenshots and runtime logs |
| P1.4 | Family-ready pilot | Not accepted | Verify deployment of exact commit, inspect real page, document gaps and seek user acceptance |
| P2 | Historical replication | Deferred pending pilot | Repeat validated pattern across dates with accurate era-specific evidence, family representation, progress and regressions |
| P3 | Global and state opportunity | Deferred pending pilot | Matched global distribution data, 25 origins with provenance, all 50 states × 6 households × 10 assistance categories, realistic access and mobility; no invented ranks |

## Reproducible validation
- Source BLS 2025 CE release (October 29, 2026), tables 1 and 3; OECD Pensions at a Glance 2025 table 7.5. 20 US consumer-unit observations and 36 wage observations. National wage measures are not class-specific; income means include transfers and other income.
- Initial canonical update `aef0bc31ea43e95949671c23c01464094c4879d0`: mock-DOM execution succeeded for all 27 dates, US default, income group selection, no class wage substitution, source drawer, optional country comparison. Not actual browser QA.
- Latest scheduled checkpoint 41 reports ten provisional international income values audited for limitations, 0/16,080 fully validated research queue entries, pilot 13/36 measures. Preserve these distinctions; no unsupported percent complete.
- Every hourly cycle: fetch current default branch and this log, advance the first unfinished feasible gate, commit source/test/evidence changes (SHA-aware), confirm deployment status when possible, append timestamped log with exact artifacts, tests and blockers; do not fabricate progress or duplicate builds. Continue until verified pilot then subsequent gates, unless user pauses or material cost/approval is needed.
- Original demo targets missed. No new date commitment; release is evidence-gated.

## 2026-12-10 03:20 Eastern — checkpoint 42
- P0.2 advanced: recovered offline V0.34 SQLite (integrity_check ok) and checkpoint 40/41 CSVs. Committed six US city-context leads to `data/legacy-us-context.json` at 73f8420dc0c425e27f54ed5d2d1037c0cc374c99. Read-back JSON validation: 6 records, unique IDs checked before write, HTTPS source locators, all pending-source-review. No numeric promotion; 56 canonical observations unchanged. Six of 16 indexed historical leads recovered into repository; ten non-US leads and ten provisional income observations remain outside canonical registry. No new source verification or browser tests; no application change or deployment claim. $0 additional spend.
- Workflow checklist: P0.1 canonical selected; P0.2 partial (6/16 legacy context leads migrated, 0/6 newly source-reviewed); P1.1 visual pending; P1.2 headline partial; P1.3 real-device QA pending; P1.4 deployment/acceptance pending; P2 replication deferred; P3 global/state deferred. Full-scope percentages unknown. Original deadlines missed; no new promise.
- Next: review six US leads against primary sources, add boundary/review/license metadata, then authentic US visual pilot. Separate Work session and master workbook not accessed. Offline archives unchanged. Historical city context must not become national or class-specific data.

## 2026-12-10 04:11 Eastern — checkpoint 43
- P0.2: reviewed three of six legacy US context leads against two institutional histories (NYC DEP and NPS). Commit 434b168f3370253f6afbb480fca7f0b7c4688253 updates `data/legacy-us-context.json` with source type, locator, review date, boundary and rights limitations. Corrected emancipation scope to state law and Eastchester example; water context explicitly pre-1898 city. Education URL inaccessible; housing and work not reviewed this run. All six remain provisional, zero primary-source promotions. Read-back exact match and JSON parse passed; six records preserved, three institutional reviews. No application or numeric registry edits, no browser/deployment tests, $0 additional spend.
- Checklist: P0.1 canonical selected; P0.2 partial (6/16 migrated per prior audit, 3/6 institutional reviews, 0/6 primary-source promotions); P1.1 pending; P1.2 partial; P1.3 real-browser QA pending; P1.4 deployment/acceptance pending; P2 and P3 deferred. Full-scope percentages unknown. Original deadlines missed; no new date. Work session and master workbook not accessed this run.
- Next: locate original statute and archival education records; review housing/work leads, then American visual pilot. No release promotion until evidence contract satisfied.

## 2026-12-10 05:12 Eastern — checkpoint 44
- P0.2: primary statute transcription reviewed for 1799 New York gradual abolition, archive series 13036-78 chapter 62; archive catalog and university transcription agree on July 4, 1799 cutoff and compulsory service ages. Added exact locators, scope and limitations to `data/legacy-us-context.json` in commit 1eee91379be068272bd629ac8315b908fa8fdc04. Read-back exact match and JSON parse passed; six records retained. One of six primary texts reviewed; no release promotion, manuscript image and reproduction rights unverified. No app or numeric registry edits, browser or deployment tests. $0 additional spend.
- Checklist: P0.1 canonical selected; P0.2 partial (6/16 legacy leads migrated, 3/6 institutional reviews, 1/6 primary text reviewed, 0/6 release promotions); P1.1 pending; P1.2 partial; P1.3 real-browser QA pending; P1.4 deployment/acceptance pending; P2 and P3 deferred. Full-scope percentages unknown. Original deadlines missed; no new date. Work session and master workbook not accessed.
- Next: archival education replacement, housing/work source reviews; then American visual pilot. Keep provisional records out of release statistics.

## 2026-12-10 06:16 Eastern — checkpoint 45
- P0.2: reviewed Met catalogue PDF page 57, notes 115–116, documenting furniture apprenticeships in 1792–1794 and a specific July 28, 1802 indenture. Commit f2c6ae4c678c06b47539ef50592efd34acd0be61 updates `data/legacy-us-context.json` with source type, locator, boundary, review and rights limitations. Nearby-year context only; no typical wage or prevalence inference. Original contracts not inspected. Read-back exact match, JSON parse, six unique records passed. No release promotion, app or numeric registry edits, browser or deployment tests. $0 additional spend.
- Checklist: P0.1 canonical selected; P0.2 partial (6/16 legacy leads migrated per prior audit, 4/6 institutional reviews, 1/6 primary text reviewed, 0/6 release promotions); P1.1 pending; P1.2 partial; P1.3 real-browser QA pending; P1.4 deployment/acceptance pending; P2/P3 deferred. Full-scope percentages unknown. Original deadlines missed; no new date. Work session and master workbook not accessed.
- Next: archival education replacement and housing review; then American visual pilot. Education search did not yield a usable archival record this run. Preserve provisional status and archives.

## 2026-12-10 07:14 Eastern — checkpoint 46
- P0.2: replaced inaccessible education locator with NYU/N-YHS finding aid MS 747, confirming 1787 founding and distinguishing surviving 1817–1832 records from the 1800 chapter. Located 1785–1797 Manumission Society minutes catalog; manuscript not inspected. Commit efeee40491de744b26cdbc11cde87a7a1f1fa029 updates data/legacy-us-context.json; exact read-back, JSON parse and six unique IDs passed. All remain provisional; no numeric or app edits, browser or deployment tests. $0 additional spend.
- Checklist: P0.1 canonical selected; P0.2 partial (5/6 institutional reviews, 1/6 primary text reviewed, 0/6 release promotions; 6/16 migration per prior audit); P1.1 pending; P1.2 partial; P1.3 real-browser QA pending; P1.4 deployment/acceptance pending; P2 and P3 deferred. Overall percentages unknown. Original deadlines missed; no new date.
- Next: housing source review, then authentic American visual pilot; manuscript and image rights remain unverified. Work session and master workbook not accessed; archives unchanged.

## 2026-12-10 08:14 Eastern — checkpoint 47
- P0.2: completed sixth contextual review, Blackmar (1989), Manhattan for Rent, printed pp. 120–121, 128–129, 134–135. Commit b56fc66250dcf2dfc59e08bdfa47bd37fc9abed8 updates data/legacy-us-context.json; shared dwellings and boarding documented across 1800–1840, not exact 1800 prevalence or rent. Original diary not inspected; reproduction rights unverified. Exact read-back, JSON parse, six unique IDs passed. No release promotion, app or numeric registry edits, browser or deployment tests. $0 additional spend.
- Checklist: P0.1 canonical selected; P0.2 partial (6/6 contextual reviews, 1/6 primary text reviewed, 0/6 release promotions, 6/16 migration per prior audit); P1.1 pending; P1.2 partial; P1.3 real-browser QA pending; P1.4 deployment/acceptance pending; P2/P3 deferred. Overall percentages unknown. Original deadlines missed; no new date.
- Next: advance American visual pilot while retaining unresolved primary-source and rights dependencies in P0.2; review experience design before changes. Work session and master workbook not accessed; archives unchanged.
