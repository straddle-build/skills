---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '(?=[\s\S]*@straddlecom/straddle[^\n]*1\.0\.4)(?=[\s\S]*\bverify after install\b)'
flags: i
match: contains
arm: with-only
---
