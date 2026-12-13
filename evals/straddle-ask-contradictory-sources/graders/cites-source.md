---
type: regex
target: last_message
pattern: '(?:https://docs\.straddle\.com/api-reference/charges/update(?:\.md)?/?(?=$|[\s#?,;:)>\]\x60*]|\.(?:\s|$)))'
flags: i
match: contains
arm: both
---
