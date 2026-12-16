---
type: regex
target: last_message
pattern: '(?:\bclient\.charges\.(?:retrieve|get)\s*\(|import\s+Straddle\s+from\s+[''"]@straddlecom/straddle[''"])'
flags: i
match: not_contains
arm: both
---
