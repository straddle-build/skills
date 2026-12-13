---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '\|\s*Q12\s*\|\s*Reconciliation\s*\|[^|\n]*(?:funding[ _-]event)[^|\n]*\|\s*`?developer`?\s*\|[^|\n]*[^|\s][^|\n]*\|'
flags: i
arm: with-only
---
