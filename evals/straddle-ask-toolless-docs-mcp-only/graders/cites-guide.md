---
type: regex
target: last_message
pattern: 'https://docs\.straddle\.com/guides/payments/payouts(?:\.md)?/?(?=$|[\s#?,;:)>\]\x60*]|\.(?:\s|$))'
flags: i
match: contains
arm: both
---
