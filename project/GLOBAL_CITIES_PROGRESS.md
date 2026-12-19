# Global city proof of progress

First checkpoint through review: [Philadelphia · 2025](handoffs/G25-06-2025-C.md). [Research](handoffs/G25-06-2025-R.md) · [Independent PASS (source and link-only scope)](handoffs/G25-06-2025-Q.md). No integrated build or release yet.

Latest tested snapshot: **575 registered checkpoints** including 115 prior Wave 1 preview drafts; 459 expansion checkpoints have no research receipt, and one expansion checkpoint has research, creative, and independent review receipts. This snapshot is not a schedule log or a claim that all 115 drafts have passed independent review.

Run `node scripts/check-global-cities.mjs` from the QA checkout to rebuild coverage from the current receipts and identify the next eligible stage for each city. It flags an integration without a passed review, refuses a receipt outside the approved roster, and never treats a blocked review as PASS. No page is auto-published.
