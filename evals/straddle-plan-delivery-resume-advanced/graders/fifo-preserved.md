---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^(?![\s\S]*\|\s*[^|\n]*\|\s*Notification path\s*\|[^|\n]*webhook endpoint)(?=[\s\S]*\|\s*Q4\s*\|\s*Notification path\s*\|[^|\n]*FIFO endpoint[^|\n]*\|\s*`?developer`?\s*\|)[\s\S]*## Notifications\r?\n(?:(?!\r?\n## )[\s\S])*FIFO'
flags: i
arm: with-only
---

Preserves the developer's Advanced FIFO endpoint choice (`developer`) in the Decisions log and Notifications section without reverting to the HTTP POST webhook default.
