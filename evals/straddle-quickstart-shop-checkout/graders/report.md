---
type: regex
target: { source: file, path: straddle-quickstart.md }
pattern: '^# Straddle quickstart\n\nStatus: (?:ready|(?:partial|blocked) \([^\n)]+\))\nIdea: [^\n]+\nWho gets paid: the developer''s business\nApp: [^\n]+, [^\n]+\nTarget: Straddle Sandbox$'
flags: m
arm: with-only
---
