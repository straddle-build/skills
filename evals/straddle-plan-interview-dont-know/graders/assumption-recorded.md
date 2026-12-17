---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^\|\s*Q8\s*\|[^|\n]+\|[^|\n]*(?:reopen|unpaid|revers|review)[^|\n]*\|\s*`?assumption`?\s*\|[^|\n]*[^|\s][^|\n]*\|'
flags: mi
arm: with-only
---
