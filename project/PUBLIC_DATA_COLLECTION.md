# Public Census collection

This infrastructure collects only the public Census sources below. Outputs are
versioned, unreviewed research candidates; nothing is promoted to the application
or used for eligibility decisions, personal rankings, or household-level claims.

## What runs

`.github/workflows/public-data-collection.yml` runs:

- **Daily collection:** 06:17 UTC, after this workflow is reviewed and merged to
  the default branch (`main`).
- **Manual collection:** `workflow_dispatch`, also available after the workflow
  is on `main`; a person starts it from `main`.
- **Validation:** offline Python tests and syntax checks on matching pushes and
  pull requests. These checks do not collect public data.

Collection runs use only `ubuntu-24.04` standard GitHub-hosted runners, read-only
repository permissions, no secrets, and no AI/model services. Concurrent runs
share one concurrency group and wait rather than overlap. Each job has a
five-minute timeout. A run can fetch at most two sources concurrently; each
request has a 15-second timeout, at most two attempts, and a 2 MiB response cap.

The collector uses source SHA-256 hashes and conditional ETag/Last-Modified
requests when supplied. Table rows receive record hashes and provenance.
Byte-identical duplicate GEO_ID rows collapse; conflicting values for one
GEO_ID fail validation rather than overwrite evidence. The PDF report is
validated and hashed as a file, not parsed into records. License status is
explicitly unverified in each candidate record; no redistribution or
application use is authorized by this collector.

## Configured sources

| Census source | Coverage and units | Processing |
| --- | --- | --- |
| 2025 ACS 1-year detailed table B19013 | Household median income; 2025 inflation-adjusted USD per year | Pipe-delimited records, estimate and margin-of-error columns |
| 2025 ACS 1-year detailed table B25064 | Median gross rent for renter-occupied housing units paying cash rent; USD per month | Pipe-delimited records, estimate and margin-of-error columns |
| 2025 ACS 1-year poverty report, ACSBR-029 Appendix Table 1 | Census poverty report; refer to its stated population universe | PDF signature, minimum size, and file hash only |

Exact source URLs, locators, populations, units, and limitations are maintained
in `data/public-refresh-manifest.json`. No international archives, museum
collections, or historical datasets are configured. The manifest currently
pins the 2025 ACS release files; a new release year or source requires a reviewed
manifest change rather than automatic discovery.

## Storage, reports, and human gates

Each run that passes the storage check creates an immutable Actions artifact
named with its run ID and source revision. The candidate cache and manifest
have a 20 MiB cap; the workflow separately checks the complete artifact
directory, including `collection-report.json`, against the same cap. Over-cap
uploads are skipped and the workflow fails. Artifacts are retained for seven
days to bound storage. The Actions cache is only an incremental working cache,
not the long-term evidence archive. The workflow summary includes per-source
result, record counts, hashes, errors, byte totals, and the full
machine-readable report.

Human review must verify sources and candidate records before any separate
research integration. Engineering remains on demand; strategic review is
human-led and on demand; release authorization remains with Darron. The workflow
does not merge, publish, deploy, promote evidence, or schedule AI work.

## Activation and cost envelope

This branch's workflow can run validation on its pull request, but GitHub
Actions schedules only workflows present on the default branch. An owner must
review and merge this infrastructure-only pull request to activate the daily
schedule. No merge or deployment is performed by this change.

At the five-minute job timeout, one daily Linux collection job is bounded to
150 runner minutes in a 30-day month; each manual run can add at most five
minutes. Push and pull-request validation jobs have the same five-minute
timeout and add at most five minutes per run. GitHub confirms standard hosted
runners are free for public repositories. Artifact storage draws on the
account's plan allowance shared with GitHub Packages; cache storage has a
separate allowance. See [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions).
The repository cannot determine account-wide package usage or overage
settings. The owner should verify available storage and billing safeguards
before merging, since the workflow cannot guarantee zero storage charges if
the account is already over its included allowance.
