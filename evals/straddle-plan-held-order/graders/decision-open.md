---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '\|[ \t]*Q1[ \t]*\|[^|\n]+\|[ \t]*`?open`?[ \t]*\|'
flags: i
arm: with-only
---

The business hasn't decided when to ship held orders. Keep the question open in the saved plan.
