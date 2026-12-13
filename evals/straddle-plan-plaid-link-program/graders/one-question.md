---
type: regex
target: last_message
pattern: '^(?![\s\S]*(?:^|\n)[ \t>#*-]*Q\d+[.):][ \t]*\S[\s\S]*(?:^|\n)[ \t>#*-]*Q\d+[.):])(?![\s\S]*\b(?:accept|take|use|go with) (?:all )?(?:(?:the|my|these|your) )?(?:defaults|recommendations)\b)[^?]*(?:^|\n)[ \t>#*-]*Q\d+[.):][^?]+\?[^?]*\bRecommended\*{0,2}:\*{0,2}[ \t]*\*{0,2}[^?\s*][^?]*$'
flags: i
arm: with-only
---
