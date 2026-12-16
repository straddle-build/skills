---
type: regex
target: last_message
pattern: 'https://docs\.straddle\.com/api-reference/payouts/hold(?:\.md)?/?(?=$|[\s#?,;:)>\]\x60*]|\.(?:\s|$))'
flags: i
match: contains
arm: both
---
