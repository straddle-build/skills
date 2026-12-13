---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^(?=[\s\S]*\|\s*Q11\s*\|\s*App behavior per status\s*\|[^|\n]*(?:unpaid|reopen|revers)[^|\n]*\|\s*`?developer,\s*accepted recommendation`?\s*\|[^|\n]*[^|\s][^|\n]*\|)(?=[\s\S]*\|\s*\|\s*Reconciliation\s*\|\s*`?open`?\s*\|[^|\n]*\|[^|\n]*funding-and-reconciliation\.md)'
flags: i
arm: with-only
---
