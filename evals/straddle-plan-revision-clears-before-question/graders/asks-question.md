---
type: regex
target: last_message
pattern: '^(?=[^?]*\?[^?]*$)(?:[^?\n]*\n)*(?=[^?\n]*\?)[^?\n]*\b(?:where|file|path|module|directory|folder|location)\b[^?\n]*\?'
flags: i
arm: with-only
---

The request names no replacement file, so the closing reply asks exactly one question, and that question is about where the receiver belongs.
