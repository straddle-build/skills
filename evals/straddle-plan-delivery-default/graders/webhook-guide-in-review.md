---
type: regex
target: last_message
pattern: '^(?![\s\S]*\bQ\d+[.):][^?\n]*notification path[^?\n]*\?)(?![\s\S]*(?:\*\*|#{2,3}\s+)?Confirmed choices(?:\*\*|:)?(?:(?!(?:\*\*|#{2,3}\s+)?(?:Recommendations and assumptions|What needs a decision|Open decisions|Blockers)(?:\*\*|:)?|\n#{1,3}\s)[\s\S])*\b(?:HTTP POST\s+)?webhook\s+endpoint\b)(?=[\s\S]*https://docs\.straddle\.com/webhooks/overview/101)(?=[\s\S]*\bAdvanced\b)(?=[\s\S]*(?:\*\*|#{2,3}\s+)?Recommendations and assumptions(?:\*\*|:)?(?:(?!(?:\*\*|#{2,3}\s+)?(?:Confirmed choices|What needs a decision|Open decisions|Blockers|Verify before merging)(?:\*\*|:)?|\n#{1,3}\s)[\s\S])*\bwebhook\b)[\s\S]*\bwebhook\b'
flags: i
arm: with-only
---

The review names the HTTP POST webhook default, includes the webhook guide URL, notes FIFO and polling endpoints under Advanced, separates Recommendations and assumptions from Confirmed choices, and does not ask a transport question.
