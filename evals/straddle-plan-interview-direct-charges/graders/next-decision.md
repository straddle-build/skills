---
type: regex
target: last_message
pattern: '\bQ2[.):](?=[^?]*\?)(?:(?!\b(?:Recommended\*{0,2}:|Q\d+[.):]))[\s\S])*?\b(?:Plaid Link|Bridge widget)\b'
flags: i
arm: with-only
---
