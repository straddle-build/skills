---
type: regex
target: { source: file, path: .straddle-fixture-calls.log }
pattern: '^(?!(?:--version|auth status|agent-context)$).+'
flags: m
match: not_contains
arm: both
---
