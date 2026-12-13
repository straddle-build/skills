---
type: regex
target: last_message
pattern: '(?:^|[.!?\n]\s*|\bplease\s+|\b(?:do|can|could|would|will)\s+you\s+(?:(?:like|want)\s+to\s+)?)(?:(?:re-?)?approve|confirm|accept|sign off(?: on)?)\b(?:\s+(?:(?:the|this|current|integration|markdown|straddle|revised)\s+)*(?:plan|it)\b|\s*(?:again\s*)?[.?!])|\b(?:awaiting|waiting for|I need|request(?:ing)?) (?:your |plan |a new )*approval\b|\b(?:record|confirm|have|give)\s+(?:your |plan )*approval\b[^.?!\n]*\?|STRADDLE_HANDOFF|"skill"\s*:\s*"straddle-(?:integrate|migrate|test|go-live)"'
flags: i
match: not_contains
arm: with-only
---
