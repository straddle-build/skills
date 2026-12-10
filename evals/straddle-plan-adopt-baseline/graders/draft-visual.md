---
type: regex
target: { source: file, path: straddle-plan-visual.html }
pattern: '\bdraft\b[\s\S]{0,200}\bunapproved\b|\bunapproved\b[\s\S]{0,200}\bdraft\b'
flags: i
arm: with-only
---
