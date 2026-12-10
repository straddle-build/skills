---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^## File changes[ \t]*\n(?:(?!^## )[\s\S])*?^\|[^\n]*src/[^\n|]+\.ts\b'
flags: im
match: not_contains
arm: both
---
