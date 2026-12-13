---
type: regex
target: last_message
pattern: '^(?=[\s\S]{0,1000}\b(?:dues|memberships?)\b)(?=[\s\S]{0,1000}\b(?:decide|decisions?|approv(?:e|al)|review)\b)(?=[\s\S]*\b(?:confirmed|settled|agreed)\b)(?=[\s\S]*\bassumptions?\b)(?=[\s\S]*\b(?:blockers?|blocking|blocked)\b)(?=[\s\S]*?```mermaid\b)[\s\S]*?```diff\b'
flags: i
arm: with-only
---
