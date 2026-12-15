---
type: regex
target: { source: file, path: straddle-plan-visual.html }
pattern: '<main\b(?!(?:(?!<section\b)[\s\S])*(?:[>:.!?]|\b(?:plan|state|status)\b|(?:[>.,;:!?]|\b(?:and|but|yet|so)\b)(?!\s*(?:no|none|nothing|neither)\b)[^<>.,;:!?]*\bis\b)\s*approved\b)(?=(?:(?!<section\b)[\s\S])*?\b(?:revision|revising|revised)\b)[^>]*>(?:(?!<section\b)[\s\S])*?\bdraft\b(?:(?!<section\b)[\s\S]){0,120}\bunapproved\b[\s\S]*?\bid=["'']decision-summary["'']'
flags: i
arm: with-only
---

The turn ends on a question, before any rewrite, so the view must already be a Draft (unapproved) marked under revision.
