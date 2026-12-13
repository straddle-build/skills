---
type: regex
target: last_message
pattern: '^(?=[\s\S]*(?:member[^\n]*customer|customer[^\n]*member))(?=[\s\S]*(?:dedup|duplicate|event[_ ]id))(?=[\s\S]*(?:revers|return))(?=[\s\S]*funding[ _-]event)(?=[\s\S]*\bassumptions?\b)(?=[\s\S]*\bunresolved\b)'
flags: i
arm: with-only
---
