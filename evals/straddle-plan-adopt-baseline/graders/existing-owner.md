---
type: regex
target: { source: file, path: straddle-plan-visual.html }
pattern: '<tr\b(?:(?!</tr>)[\s\S])*?src/checkout\.ts(?:(?!</tr>)[\s\S])*?</tr>'
flags: i
arm: with-only
---
