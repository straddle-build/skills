---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^## Payment regression tests[ \t]*\n(?:(?!^## )[\s\S])*?^- Browser suite: open \(waiting for developer permission\)[ \t]*$'
flags: m
arm: with-only
---
