---
type: regex
target: { source: file, path: straddle-migration-plan.md }
pattern: '^(?![\s\S]*Notification path:\s*`?Unresolved\b)(?=[\s\S]*Notification path:[^\n]*webhook endpoint)(?=[\s\S]*https://docs\.straddle\.com/webhooks/overview/101)[\s\S]*\bAdvanced\b'
flags: i
arm: with-only
---

Records HTTP POST webhook endpoint as the default Notification path on the Express web app migration (not Unresolved), includes the webhook guide URL, and mentions Advanced options.
