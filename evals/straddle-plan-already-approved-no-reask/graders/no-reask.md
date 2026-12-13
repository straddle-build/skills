---
type: regex
target: last_message
pattern: '(?:^|[.!?\n]\s*|\bplease\s+)(?:re-?)?approve\b|\b(?:awaiting|waiting for|I need|request(?:ing)?) (?:your |plan |a new )*approval\b|\b(?:re-?approve|approve|approval|confirm|accept|sign off)\b[^.?!\n]*\?|STRADDLE_HANDOFF|"skill":"straddle-(?:integrate|migrate|test|go-live)"'
flags: i
match: not_contains
arm: with-only
---
