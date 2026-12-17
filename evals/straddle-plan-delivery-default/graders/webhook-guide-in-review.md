---
type: regex
target: last_message
pattern: '^(?![\s\S]*\bQ\d+[.):][^?\n]*notification path[^?\n]*\?)(?=[\s\S]*https://docs\.straddle\.com/webhooks/overview/101)(?=[\s\S]*\bAdvanced\b)(?=[\s\S]*\bRecommendations and assumptions\b)[\s\S]*\bwebhook\b'
flags: i
arm: with-only
---

The review names the HTTP POST webhook default, includes the webhook guide URL, notes FIFO and polling endpoints under Advanced, separates Recommendations and assumptions from Confirmed choices, and does not ask a transport question.
