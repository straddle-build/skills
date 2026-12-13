---
type: regex
target: last_message
pattern: '^(?=[\s\S]{0,1200}\b(?:chang(?:e|es|ed|ing)|files?|creat(?:e|es|ed|ing)|add(?:s|ed|ing)?|charges?|dues|memberships?)\b)(?=[\s\S]{0,1200}\b(?:decide|decisions?|approv(?:e|al)|review|confirm(?:ed)?)\b)(?=[\s\S]*\b(?:confirmed|settled|agreed)\b)(?=[\s\S]*\b(?:assumptions?|unresolved)\b)(?=[\s\S]*\b(?:blockers?|blocking|blocked)\b)(?=[\s\S]*\bretr(?:y|ies|ied|ying)\b)(?=[\s\S]*\b(?:duplicat\w*|dedup\w*|idempoten\w*)\b)(?=[\s\S]*\b(?:fail(?:s|ed|ure|ures)?|returns?|returned|reversed)\b)(?=[\s\S]*(?:\bapprov(?:e|al)\b[^\n]{0,200}\b(?:what|which|anything|something)\b[^\n.?!]{0,60}\b(?:chang\w*|correct\w*|fix\w*|revis\w*|adjust\w*|differ\w*|wrong)\b|\b(?:what|which|anything|something)\b[^\n.?!]{0,60}\b(?:chang\w*|correct\w*|fix\w*|revis\w*|adjust\w*|differ\w*|wrong)\b[^\n]{0,200}\bapprov(?:e|al)\b|\bapprov(?:e|al)\b[^\n]{0,200}\b(?:request|ask for|send|give me|list)\s+(?:any\s+|your\s+)?(?:chang\w*|corrections?|revisions?|edits?)\b))(?=[\s\S]*?```mermaid\b)[\s\S]*?```diff\b'
flags: i
arm: with-only
---

The closing reply reads as a review without a browser. Its first 1,200 characters say what changes and what needs a decision. It separates confirmed choices, assumptions or unresolved items, and blockers. It covers retries, duplicate prevention or idempotency, and failure or return handling. It shows a Mermaid sequence before a `diff` file tree, and it asks the developer to approve the plan or say what to change.
