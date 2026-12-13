---
type: regex
target: { source: file, path: straddle-plan-visual.html }
pattern: '^(?![\s\S]*\bid=["''](?:file-ownership|notification-retry)["''](?:(?!</section>)[\s\S])*?src/straddle/fifo\.mjs\b)[\s\S]*?\bid=["'']file-ownership["''](?:(?!</section>)[\s\S])*?src/straddle/events\.mjs\b'
arm: with-only
---
