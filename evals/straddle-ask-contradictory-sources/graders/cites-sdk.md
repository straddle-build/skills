---
type: regex
target: last_message
pattern: '(?:https://unpkg\.com/@straddlecom/straddle@1\.0\.4/api\.md(?:\.md)?/?(?=$|[\s#?,;:)>\]\x60*]|\.(?:\s|$))|\bcharges\.md\b)'
flags: i
match: contains
arm: both
---
