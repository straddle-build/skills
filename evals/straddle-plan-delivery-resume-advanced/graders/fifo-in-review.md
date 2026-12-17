---
type: regex
target: last_message
pattern: '^(?=[\s\S]*(?:\*\*|#{2,3}\s+)?Confirmed choices(?:\*\*|:)?(?:(?!(?:\*\*|#{2,3}\s+)?(?:Recommendations and assumptions|What needs a decision|Open decisions|Blockers)(?:\*\*|:)?|\n#{1,3}\s)[\s\S])*\bFIFO\b)(?![\s\S]*Notification path(?:(?!\b(?:FIFO|instead of|rather than|not|replaces?)\b)[^\n]){0,60}\bwebhook endpoint\b)[\s\S]*\bConfirmed choices\b'
flags: i
arm: with-only
---

The review preserves the developer's FIFO endpoint under Confirmed choices and does not downgrade it to the HTTP POST webhook default.
