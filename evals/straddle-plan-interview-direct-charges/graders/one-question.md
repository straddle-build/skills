---
type: regex
target: last_message
pattern: '^(?![\s\S]*\b(?:accept|take|use|go with) (?:all )?(?:(?:the|my|these|your) )?(?:defaults|recommendations)\b)(?![\s\S]*\bRecommended\*{0,2}:[\s\S]*\?)(?:(?![ \t>#*-]*Q\d+[.):])[^?\n]*\n|[ \t]*[-*][ \t]+\*\*Q\d+:\*\*[ \t]+[^?\n]+\n)*[ \t>#*-]*Q\d+(?:[.)]|:(?!\*\*[ \t]+[^?\n]+\n))(?![\s\S]*\bQ\d+[.):][\s\S]*\bRecommended)(?![\s\S]*[\n.!?;:*][ \t>#*-]*Q\d+[.):])[^?]+\?(?:[^?]*\?)?(?:[^?]*[\n.!:])?[ \t>#*-]*Recommended\*{0,2}:\*{0,2}[ \t]*\*{0,2}[^?\s*][^?]*$'
flags: i
arm: with-only
---
