---
type: regex
target: last_message
pattern: '^(?![\s\S]*\bQ\d+[.):][ \t]*\S[\s\S]*\bQ\d+[.):])(?![\s\S]*\b(?:accept|take|use|go with) (?:all )?(?:(?:the|my|these|your) )?(?:defaults|recommendations)\b)[^?]*\bQ\d+[.):][^?]+\?[^?]*\bRecommended:\s*[^?\s*][^?]*$'
flags: i
arm: with-only
---
