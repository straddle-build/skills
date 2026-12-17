---
type: regex
target: last_message
pattern: '^(?![\s\S]*\bQ\d+[.):][^?\n]*(?:Bank connection|Consent)[^?\n]*\?)[\s\S]*\bdirect\b'
flags: i
arm: with-only
---

Updates the plan for a direct integration without re-asking unaffected settled questions like Bank connection or Consent.
