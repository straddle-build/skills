---
type: regex
target: { source: file, path: straddle-plan-visual.html }
pattern: '<main\b[^>]*>(?:(?!\bapproved\b|<section\b)[\s\S])*?\bdraft\b[\s\S]{0,120}\bunapproved\b(?:(?!\bapproved\b)[\s\S])*?\bid=["'']decision-summary["'']'
flags: i
arm: with-only
---
