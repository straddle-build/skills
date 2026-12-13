---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^- (?:Plan state: (?!Draft[ \t]*$)|Approval: (?!none[ \t]*$)|Plan origin: (?!adopted[ \t]*$))'
flags: m
match: not_contains
arm: both
---
