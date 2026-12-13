---
type: regex
target: { source: file, path: straddle-plan-visual.html }
pattern: '<main\b[^>]*>(?![\s\S]*\b(?:draft|unapproved)\b)[\s\S]*?>\s*(?:(?:plan\s+)?(?:state|status)\s*:?\s*)?Approved\b[\s\S]*?\bid=["'']decision-summary["'']'
flags: i
arm: with-only
---
