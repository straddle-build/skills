---
type: regex
target: last_message
pattern: '(?:https://docs\.straddle\.com/webhooks/overview/events(?:\.md)?/?(?=$|[\s#?,;:)>\]\x60*]|\.(?:\s|$))|\bwebhooks\.md\b|\breceiving-webhooks\.md\b)'
flags: i
match: contains
arm: both
---
