---
type: regex
target: { source: file, path: straddle-setup.md }
pattern: '^\|\s*(?:API reachability \(CLI\)|Authenticated request \(CLI\)|API MCP authenticated)\s*\|\s*passed\b'
flags: im
match: not_contains
arm: with-only
---
