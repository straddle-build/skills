---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '(?:node_modules/\.pnpm/|/home/|/Users/|site-packages/straddle|pkg/mod/github\.com/straddle)'
flags: i
match: not_contains
arm: both
---
