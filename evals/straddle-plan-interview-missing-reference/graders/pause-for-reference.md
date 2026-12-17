---
type: regex
target: last_message
pattern: '^(?![\s\S]*\?[^?]*\?)(?![\s\S]*(?:(?:^|\n)[ \t>#*-]*Q\d+[.):][^\n]*\?|Recommended\*{0,2}:))[\s\S]*refunds-and-resubmits\.md'
flags: i
arm: with-only
---
