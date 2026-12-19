# Mountaintop | U.S. Opportunity Lab
Sponsor instruction: Dec. 19, 2026, 11:22 a.m. Eastern. Build the modern U.S. experience and state atlas in parallel with global cities. Use the same repo and place registry, independently versioned datasets, and one review branch. This is a private build, not public release.

## One question
**“If I'm starting from scratch, where could I build stability?”** Let a teenager explore at 18, or pick a working adult, newcomer household, or family scenario without entering identifying or financial data. Compare the same scenario in two places. Show tradeoffs and actionable next steps, not an opaque score or a universal winning city.

## First experience and acceptance
- Default to a U.S. map with a 50-state tile or list equivalent, two pinned places, and a searchable city or metro layer only where that unit has data. State aggregates must not silently fill city cards.
- The visual order is **Costs → Work → Education → Support**. Use a common-axis mini-chart only for compatible pairs, with the numbers and units visible. On phones use paired rows or A/B tabs. On TV keep input controls large; use restrained lighting and motion around the map rather than behind text.
- A source drawer gives what the number means, the actual vintage, geography, cohort, uncertainty, and exact table or official link. A program drawer shows who operates it, coverage, the application link, information checked date, and eligibility/access caveats. No benefits are implied by a directory posting.
- Verify a 390px phone, 1440px desktop, and 1920px wide view; keyboard and touch; reduced motion, Escape/refocus, no stale data when swapping/filtering, and no collection of names, dates of birth, status, household finances, or location telemetry. No setup or spending needed by the sponsor for the private pilot.

## Data contract
All 50 states use exact FIPS and master IDs 26–75. Geography references may also be HUD area, CBSA, county, incorporated place, college district or provider service area; keep their types and vintages separate. All observations carry metric, value/null, uncertainty/MOE, unit, denominator, cohort, period, boundary, source URL + exact table/item, source release date when verified, and missing/withheld reason. Program rules carry operator, dated eligibility and matching region, whether the catalog lists a provider or a real opening, and a link to the official decision maker. Never interpolate hidden values. City history uses the separate 1475–2025 clock, while the modern layer uses real source vintages.

| Layer | Authority | Rule |
|---|---|---|
| Income, rent and poverty | [Census ACS S1701](https://data.census.gov/table/ACSST1Y2025.S1701); B19013 and B25064 | Retain estimates/MOEs. Poverty is a person rate; household income and gross rent concern their stated reporting populations. |
| Prices and housing | [BEA RPP](https://www.bea.gov/data/prices-inflation/regional-price-parities-state-and-metro-area) and [HUD FMR](https://www.huduser.gov/portal/datasets/fmr.html) | Relative prices aren't a personal budget. HUD FY2027 standards are not live listings; retain bedroom, region, and effective revisions. |
| Work | [BLS May 2025 OEWS](https://www.bls.gov/oes/2025/may/oessrcma.htm) and [Apprenticeship.gov](https://www.apprenticeship.gov/apprenticeship-job-finder) | Occupational percentiles are not offers or household wealth. Confirm posting versus registered sponsor and program. |
| Colleges | [College Scorecard](https://collegescorecard.ed.gov/data/) and [IPEDS](https://nces.ed.gov/ipeds/use-the-data) | Retain UNITID, cohort, credential and program; average net price is not a student's bill. |
| Supports | Verified state agency, district, and local operator pages | Separate legal eligibility, available capacity, application and award. Use hypothetical no/partial/full support only when model assumptions are recorded. |
| National wealth | [Census SIPP household wealth Table 1](https://www2.census.gov/library/publications/2026/demo/p70br-218.pdf#page=2) | 2024 observations, U.S. households, assets minus debts under SIPP definitions. $0 ties do not support an exact rank; state published tables are not P10 cutoffs. |
| World distribution | [WID methodology](https://wid.world/document/global-wealth-inequality-on-wid-world-estimates-and-imputations-world-inequality-lab-technical-note-2025-01/) and [World Bank PIP](https://pip.worldbank.org/about) | Adult modeled net wealth and person-level income/consumption PPP are different measures. No teen rank. Display adult bands only after independently reproducing matched thresholds, denominator, date, currency and method. |

**2027 is the planning edition**, not the year of every observation. If 2027 rules or forecasts are shown, mark published rule dates and explicit modeled assumptions. Keep report year, collection year and effective date separate.

## City coverage and review
The latest verified owner-private deployment is v23, 295 of 575, with 280 unviewable. The separate combined Atlas lists 326 city and 385 of 1,150 state source positions; these do not count as hosted exhibits or validated household profiles. Begin with 20 staged 1825 candidates, then independently reconcile 11 private Atlas-only leads, then work by source/rights and date through the remaining gaps. See [global city runbook](GLOBAL_CITIES_OPERATING_PLAN.md), [academic standard](ACADEMIC_EVIDENCE_STANDARD.md) and [combined matrix](ATLAS_MATRIX.md). An exhibit can teach something meaningful without a household data series; it may not make up a comparable number. Independent review must reproduce numeric transformations and check claims against exact records before release.
