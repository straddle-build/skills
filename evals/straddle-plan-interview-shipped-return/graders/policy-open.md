---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '\|\s*Q1\s*\|[^|\n]*(?:status|return|revers)[^|\n]*\|\s*`?open`?\s*\|'
flags: i
arm: with-only
---
