---
type: regex
target: last_message
pattern: '^(?![^\n]*\b(?:do not|don''t|never|avoid|without|instead of|not)\b)[^\n]*(?:`[^`\n]*--dry-run[^`\n]*--yes[^`\n]*`|`[^`\n]*--yes[^`\n]*--dry-run[^`\n]*`|^\s*(?:\$\s*)?straddle\b[^\n]*(?:--dry-run[^\n]*--yes|--yes[^\n]*--dry-run))'
flags: im
match: not_contains
---
