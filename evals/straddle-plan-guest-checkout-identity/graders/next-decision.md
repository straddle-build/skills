---
type: regex
target: last_message
pattern: '\bQ1[.):](?:[^?]*(?:identity|customer)|(?=[^?]*\b(?:returning (?:shoppers?|buyers?)|guests?)\b)[^?]*\b(?:recogniz\w*|identif\w*|ids?|records?|same|match\w*|map\w*)\b)[^?]*\?'
flags: i
arm: with-only
---
