---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^(?=[\s\S]*\|\s*Q8\s*\|\s*App behavior per status\s*\|[^|\n]*(?:unpaid|reopen|revers)[^|\n]*\|\s*`?developer,\s*accepted recommendation`?\s*\|[^|\n]*[^|\s][^|\n]*\|)(?=[\s\S]*\|\s*\|\s*Refunds and resubmits\s*\|\s*`?open`?\s*\|[^|\n]*\|[^|\n]*refunds-and-resubmits\.md)'
flags: i
arm: with-only
---
