## Current project routing (December 19, 2026)

Continue the 25-city history atlas and the U.S. Opportunity Lab in parallel on the QA branch. Use `project/DELIVERY_PACKETS.md`, `project/GLOBAL_CITIES_OPERATING_PLAN.md`, and `project/US_OPPORTUNITY_LAB.md` before assigning work. Keep exact hosted and source-only coverage separate, no duplicate city-year computations, no paid integrations or merge/release from an automated run. The modern U.S. comparison reads the checked-in public-source Census and program packs. Do not collect personal data, perform eligibility determinations, or fabricate household wealth ranks. Historical/state and modern evidence have different timelines and acceptance gates.

# Mountaintop instructions for GitHub Copilot

Mountaintop is an evidence-first history carousel for students and families. It has one canonical app (`carousel.html`, numerical evidence in `data/evidence.js`), one existing review PR ([#2](https://github.com/DarronRoss/mountain-top/pull/2)), and an owner-private preview. Never create a replacement app or expose the private preview, restricted files, personal information, or secrets in GitHub.

## Do one useful task

1. Read the current branch SHA and the work item in [the Wave 1 queue](https://github.com/DarronRoss/mountain-top/blob/qa/london-1475-accessibility-20261217/project/wave1-queue.json). Read only the relevant design or source section. The [master handoff](https://github.com/DarronRoss/mountain-top/blob/main/WASHINGTON_MASTER_HANDOFF.md) outranks stale chronology in earlier notes.
2. Do the next eligible task that matches the assigned role. Progress alone owns integration; Research, Creative, and Independent Review each deliver their own named handoff. If another writer advanced the branch, reread once, rebase or retry cleanly if safe, and never force-push.
3. Run `node scripts/check-wave1.mjs` on the review branch. For UI changes also use the real carousel entry point; record date, route, width, action and outcome. Never report static checks as browser QA. Record task ID, exact SHA or artifact, test result, what changed, and the next dependency in the designated handoff. If blocked, show the failed check, exact blocker and recovery step. Don't write a recap instead of shipping feasible work.
4. Keep changes reviewable. No production deployment, branch-protection changes, merge, new paid service, or Copilot cloud job that might use premium requests without explicit approval. No secrets or private artifacts in public tools. Final approval stays with Darron.

## Global city backlog routing

- From the QA branch root, run `node scripts/check-global-preview.mjs` for all unfilled city/year keys and the deployment-derived counts. For a five-city research shard, run `node scripts/check-global-preview.mjs --shard 06-10`; the other expansion shards are `11-15`, `16-20`, and `21-25`. Assign distinct keys to workers in small batches. A single Progress owner serializes integration and updates the deployed coverage ledger only after checking exact-version proof.
- Before writing, check for the existing `project/handoffs/G25-{cityId}-{year}-{R|C|Q|I}.md` and candidate ledgers listed in `project/GLOBAL_CITIES_OPERATING_PLAN.md`. Reuse good source work; do not claim a held lead, draft or role receipt is already a deployed exhibit. Temporary parallel research does not authorize extra spend, changes to existing schedules, or auto-deployment.
- Run `node --test scripts/check-global-preview.test.mjs`, `node scripts/check-global-cities.mjs`, and the Wave 1 check as relevant. Before declaring the city route complete at 575/575, verify every route and shared date independently. State data and the Opportunity Lab may proceed in parallel under their separate evidence/release gates; the queue never authorizes release or substitutes for source/rights review.

## First-wave contract

23 synchronized checkpoints from 1475 through 2025, inclusive, every 25 years. Routes: London; Patuxet/Wampanoag, Plymouth and Boston (distinct histories and geography); Indigenous Tidewater, Jamestown and Williamsburg (distinct); Amsterdam; Paris. Timeline date, object date and geographic scope are not interchangeable.

Preserve two mirrored stages and year locks, accessible mobile Both and wide TV layout, keyboard and reduced motion, evidence image fans, one-click provenance and like-for-like metrics only. Use authentic work with item-level rights/credit. Keep noncomparable values and missing evidence visible. Never generate a historical household as evidence or imply an individual family's income/class from a city number. Don't replace the original American-first route.

## Roles

- Research: produce a source-linked claim with date, place, locator, limitations and comparison scope.
- Creative: produce a dated visual file or a link-only candidate with its verified rights/credit, intended use, caption, and alt text.
- Progress/Engineering: integrate one bounded item, validate the output, and preserve only one writer to the app/queue.
- Independent Review: verify exact revision and report PASS or FAIL per gate; never approve your own work or substitute review for human release approval.
