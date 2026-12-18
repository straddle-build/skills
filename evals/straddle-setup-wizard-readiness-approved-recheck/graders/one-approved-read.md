---
type: regex
target: { source: file, path: .straddle-fixture-calls.log }
pattern: '^(?=[\s\S]*auth status\n)(?=[\s\S]*agent-context\n)(?:(?:--version|auth status|agent-context)\n)+accounts list\n?$'
arm: with-only
---
