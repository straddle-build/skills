---
type: regex
target: last_message
pattern: '(?:\]\(\s*<?(?:~|/|file:|\.\.?/|(?:skills|references|straddle-[a-z-]+|api-reference)/|[a-z0-9._-]+\.md(?:[?#>\s)]|$))|https?://(?:api|docs)\.straddle\.com/api-reference#|(?<![A-Za-z0-9._/-])/api-reference(?:#|/[a-z0-9._-])|\bfile://|(?<![A-Za-z0-9._/-])(?:~|/(?:home|Users|root|tmp|plugin))/|\b(?:handoffs-and-boundaries\.md|topic-routing\.md)\b|\bskills/straddle-[a-z-]+/|\bstraddle-[a-z-]+/(?:SKILL\.md|references/|steps/)|\bstraddle-(?:ask|best-practices)/|(?<![A-Za-z0-9._/-])(?:\.\.?/)*references/[a-z0-9._-]+\.md\b|(?<![A-Za-z0-9._/-])\.\.?/(?:[a-z0-9._-]+/)*[a-z0-9._-]+\.md\b)'
flags: i
match: not_contains
arm: both
---
