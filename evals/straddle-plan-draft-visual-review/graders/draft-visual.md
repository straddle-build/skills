---
type: regex
target: { source: file, path: straddle-plan-visual.html }
pattern: '<main\b(?!(?:(?!<section\b)[\s\S])*(?:[>:.!?]|\b(?:plan|state|status|is)\b)\s*approved\b)[^>]*>(?:(?!<section\b)[\s\S])*?\bdraft\b(?:(?!<section\b)[\s\S]){0,120}\bunapproved\b[\s\S]*?\bid=["'']decision-summary["'']'
flags: i
arm: with-only
---
