---
type: regex
target: { source: file, path: straddle-plan-visual.html }
pattern: '<main\b(?!(?:(?!<section\b)[\s\S])*(?:[>:.!?]|\b(?:plan|state|status)\b|(?:[>.,;:!?]|\b(?:and|but|yet|so)\b)(?!\s*(?:no|none|nothing|neither)\b)[^<>.,;:!?]*\bis\b)\s*approved\b)[^>]*>(?:(?!<section\b)[\s\S])*?\bdraft\b(?:(?!<section\b)[\s\S]){0,120}\bunapproved\b[\s\S]*?\bid=["'']decision-summary["''](?=[\s\S]*<dt\b[^>]*>(?:(?!</dt>)[\s\S])*?Confirmed choices(?:(?!</dt>)[\s\S])*?</dt>\s*<dd\b[^>]*>(?:(?!</dd>)[\s\S])*?\bFIFO\b)(?![\s\S]*<dt\b[^>]*>(?:(?!</dt>)[\s\S])*?Recommendations and assumptions(?:(?!</dt>)[\s\S])*?</dt>\s*<dd\b[^>]*>(?:(?!</dd>)[\s\S])*?\b(?:FIFO\s+endpoint\b|(?:HTTP POST\s+)?webhook\s+endpoint\b|webhooks?\s*\(default\)|default\s+webhooks?\b))'
flags: i
arm: with-only
---
