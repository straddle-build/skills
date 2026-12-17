---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^(?![\s\S]*\|\s*[^|\n]*\|\s*Notification path\s*\|[^|\n]*\bwebhook endpoint\b)(?=[\s\S]*\|\s*[^|\n]*\|\s*Notification path\s*\|[^|\n]*polling endpoint[^|\n]*\|[^|\n]*polling-consumer\.ts)[\s\S]*polling endpoint'
flags: i
arm: with-only
---

Preserves the existing polling endpoint from `src/straddle/polling-consumer.ts` instead of reverting to the HTTP POST webhook default.
