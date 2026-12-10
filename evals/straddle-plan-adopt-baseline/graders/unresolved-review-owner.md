---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^## Unresolved decisions[ \t]*\n(?:(?!^## )[\s\S])*?\b(?:review|queue)\b'
flags: im
arm: with-only
---
