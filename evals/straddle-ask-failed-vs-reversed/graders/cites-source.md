---
type: regex
target: last_message
pattern: '(?:https://docs\.straddle\.com/guides/payments/statuses(?:\.md)?/?(?=$|[\s#?,;:)>\]\x60*]|\.(?:\s|$)))'
flags: i
match: contains
arm: both
---
