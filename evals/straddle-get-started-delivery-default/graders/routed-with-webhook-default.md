---
type: regex
target: last_message
pattern: '^(?![\s\S]*"status"\s*:\s*"needs_input")(?=[\s\S]*Status:\s*routed)(?=[\s\S]*STRADDLE_HANDOFF\s*\{"skill":"straddle-get-started","status":"routed")(?=[\s\S]*https://docs\.straddle\.com/webhooks/overview/101)(?=[\s\S]*\bAdvanced\b)[\s\S]*\bwebhook\b'
flags: i
arm: with-only
---

Routes the Express web app with `Status: routed` using the HTTP POST webhook default and webhook guide link, noting Advanced FIFO/polling options without blocking on `needs_input` for delivery.
