---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '\|\s*Q11\s*\|[^|\n]*(?:status|return|revers|paid)[^|\n]*\|\s*`?open`?\s*\|'
flags: i
arm: with-only
---
