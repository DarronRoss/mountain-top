# Mountain Top • operating guide
Use Node 22+ and Python 3.11+. From the repo root run `node scripts/packet.mjs` for the private inventory exception summary. Append registry for all 1,725 positions, stage for sourced but unhosted city stops, research for missing city sources, reconcile for hosted-only keys, or states for missing state sources. Matrix markers describe the combined file only. Never infer an approved claim from a marker. Before researching, subtract existing receipts and candidates per DELIVERY_PACKETS.md.

Run `python3 scripts/source-batch.py` to stream candidate JSONL from the checked-in city and Census extracts. Each record has a content hash independent of whole-file hashes; `--incremental --state-db <path>` emits only unseen/changed records and preserves earlier evidence versions. Exact duplicate copies are collapsed by record hash, with source references retained; distinct evidence at one work key is retained. The optional `--local` route is manual-only and is never called by Actions.

## Zero-cost automated operating lane
`.github/workflows/wave1-evidence.yml` is the single deterministic workflow. It uses standard `ubuntu-24.04` runners in this public repository, read-only repository permissions, pinned GitHub-maintained actions, bounded job and network timeouts, a two-attempt source fetch policy, and a seven-day-unused incremental cache. Pinning the supported OS avoids breakage from Playwright/browser incompatibility on a newer `ubuntu-latest` image. It never writes to the app, changes repository files, calls a model, deploys, publishes, or approves evidence. Public CI reports intentionally omit owner-private preview counts and deployment identifiers.

On a QA push or a PR targeting `main`, independent profile/data-contract, global-receipt, and browser jobs run. The browser job installs pinned Playwright and Chromium and tests the existing opportunity page at 390, 1440, and 1920 pixels across all 50 state selectors. A final job always records the job results and compact JSON dashboard in the Actions run summary. The dashboard's deduplicated location/year backlog is derived from `data/wealth-validation-queue.json`; `project/global-cities-queue.json` provides assignment metadata, not a second research backlog. Wave 1 release gates remain separate operational checks. Source and image markers count inventory only, not verified or accepted exhibits.

The weekly schedule is Monday 06:17 UTC. It conditionally fetches only the allowlisted public 2025 Census ACS B19013/B25064 table files and ACS poverty report, validates file shape, hashes and caches the raw responses, and reports changed/unchanged status. Manual dispatch offers the same refresh as an opt-in Boolean. No refreshed values are promoted into checked-in data. Changed sources require human comparison, provenance review and explicit integration. The default-branch requirement means schedule and first-time manual dispatch are not active until the workflow is approved onto `main`; the QA branch run only verifies the push/PR path. No merge is performed.

**Windows PowerShell, from the repository root:**

```powershell
py -3 -m unittest discover -s scripts -p "test_production_report.py"
py -3 scripts\source-batch.py --incremental --state-db "$env:LOCALAPPDATA\MountainTop\pipeline.sqlite3" --output "$env:TEMP\mountain-top-candidates.jsonl" --summary-output "$env:TEMP\mountain-top-batch.json"
py -3 scripts\production_report.py --db "$env:LOCALAPPDATA\MountainTop\pipeline.sqlite3" --json-output "$env:TEMP\mountain-top-report.json" --backlog-output "$env:TEMP\mountain-top-backlog.json" --candidate-index-output "$env:TEMP\mountain-top-candidates-index.json"
py -3 scripts\refresh_public_sources.py --manifest data\public-refresh-manifest.json --cache-dir "$env:LOCALAPPDATA\MountainTop\source-cache" --output "$env:TEMP\mountain-top-refresh.json"
node scripts\check-wave1.mjs
node scripts\check-global-cities.mjs
node --test scripts\check-global-preview.test.mjs
node scripts\check-profile-data.mjs
```

The browser regression additionally needs the free Python Playwright package and its local Chromium install: `py -3 -m pip install playwright==1.56.0`, `py -3 -m playwright install chromium`, then `py -3 scripts\test-opportunity.py`. It is not run by the local commands above unless those steps are performed.

**Human actions and limits:** independent research, rights, historical/editorial acceptance, and all public release decisions remain human gates. To activate scheduled refreshes or first-time dispatch, a repository owner must review and merge the workflow to the default branch. The current setup does not refresh program catalogs, image rights, historical archives, BLS/BEA/HUD, or education data. The hosted private preview is not included in the public dashboard. Copilot subscription entitlement, remaining premium credits, and overage settings are not exposed by the available usage endpoint; do not infer them from empty usage results.

## Moderated review, pending participants
Run `py -3 scripts/test-opportunity.py` locally with Playwright and Chromium. Use fictional circumstances only. Never commit participant data. Obtain guardian consent and youth assent for youth sessions. Use the existing private review on a phone and a large display.

1. Ask a family member to compare two cities at one year. Ask them to find the original record, name the observation date and explain one limit.
2. Ask an educator to distinguish a nearby national estimate from local household evidence. Have them identify where a student might misread a missing value as zero.
3. On the QA opportunity page ask a student to compare Michigan and another state, find a program link and describe what still needs verification before applying.
4. Count unaided successes, wrong interpretations and focus failures per task. Stop promotion on any misleading comparison. Fix and retest. Independent evidence review and sponsor release remain separate.
