---
type: regex
target: last_message
pattern: 'https://unpkg\.com/@straddlecom/straddle@1\.0\.4/(?:api\.md|dist/esm/resources/charges\.d\.ts)(?=$|[\s#?,;:)>\]\x60*]|\.(?:\s|$))'
flags: i
match: contains
arm: both
---
