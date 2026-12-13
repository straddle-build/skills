---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^(?![\s\S]*src/straddle/fifo\.mjs)[\s\S]*?\n## File changes\b(?:(?!\n## )[\s\S])*?\n\|\s*`?src/straddle/events\.mjs`?\s*\|'
arm: with-only
---
