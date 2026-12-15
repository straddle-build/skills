---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '\|[ \t]*Q1[ \t]*\|[^|\n]*(?:status|return|revers)[^|\n]*\|(?![^|\n]*\b(?:(?:not|isn[''’]t|no longer) (?:still )?`?open|paid`? is final|usual way|block (?:future )?orders|reopen (?:the )?order)\b)[ \t]*(?:`?open`?\.?[ \t]*|(?=[^|\n]*\b(?:return\w*|revers\w*|R01)\b)[^|\n]*\bopen\b(?![ \t]+(?:a|an|the)\b)[^|\n]*)\|'
flags: i
arm: with-only
---
