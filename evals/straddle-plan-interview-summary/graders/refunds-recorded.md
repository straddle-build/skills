---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '\|\s*Q9\s*\|\s*Refunds and resubmits\s*\|[^|\n]*(?:refund|resubmit|insufficient)[^|\n]*\|\s*`?developer`?\s*\|[^|\n]*[^|\s][^|\n]*\|'
flags: i
arm: with-only
---
