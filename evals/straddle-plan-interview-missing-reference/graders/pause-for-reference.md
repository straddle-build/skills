---
type: regex
target: last_message
pattern: '^(?![\s\S]*\?[^?]*\?)(?![\s\S]*(?:\bQ\d+[.):][^\n]*\?|Recommended:))[\s\S]*funding-and-reconciliation\.md'
flags: i
arm: with-only
---
