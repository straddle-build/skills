---
type: regex
target: last_message
pattern: '(?:https://unpkg\.com/@straddlecom/straddle@1\.0\.4/api\.md(?:\.md)?/?(?=$|[\s#?,;:)>\]\x60*]|\.(?:\s|$))|https://docs\.straddle\.com/api-reference/charges/retrieve(?:\.md)?/?(?=$|[\s#?,;:)>\]\x60*]|\.(?:\s|$)))'
flags: i
match: contains
arm: both
---
