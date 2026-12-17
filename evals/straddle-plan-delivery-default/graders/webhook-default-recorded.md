---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^(?![\s\S]*\|\s*Q\d+\s*\|\s*Notification path\s*\|)(?=[\s\S]*\|\s*\|\s*Notification path\s*\|[^|\n]*webhook[^|\n]*\|\s*`?(?:assumption \(default\)|default(?:\s*\([^|\n]+\))?)`?\s*\|)[\s\S]*https://docs\.straddle\.com/webhooks/overview/101'
flags: i
arm: with-only
---

Records HTTP POST webhook endpoint as an unnumbered supported default (`assumption (default)`) rather than a developer answer or open question, and cites the webhook guide.
