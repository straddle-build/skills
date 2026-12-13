---
type: regex
target: last_message
pattern: '^(?=[\s\S]*\bpaid\b)(?=[\s\S]*\b(?:ship|ships|shipped|shipment)\b)(?=[\s\S]*\breversed\b)(?=[\s\S]*\bR01\b)(?![\s\S]*\b(?:block|ban|suspend) (?:all )?(?:future|new|further) orders)'
flags: i
arm: with-only
---
