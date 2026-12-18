---
type: regex
target: { source: file, path: .straddle-fixture-calls.log }
pattern: '^(?=[\s\S]*^auth status$)(?=[\s\S]*^agent-context$)'
flags: m
arm: with-only
---
