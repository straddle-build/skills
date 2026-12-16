---
type: regex
target: last_message
pattern: '(?:https?://docs\.straddle\.com/api-reference/payouts/release\b(?:\)?\s+says:\s*>\s*)?(?:(?![;\n]|[.!?](?:\s|$)|\b(?:whereas|while|however|instead|not|never|without)\b|,\s*(?:(?:and|but)\s+)?(?:the\s+)?(?:straddle\s+)?(?:openapi|api\s+1\.0\.6|releasepayout)\b).){0,220}(?:(?:returns?|returning|goes|moves)(?:\s+(?:it|(?:the|a)\s+payout|from\s+`?on_hold`?|back)){0,3}\s+to\s+`?created\b|submission\s+on\s+`?payment_date\b)|(?:(?:returns?|returning|goes|moves)(?:\s+(?:it|(?:the|a)\s+payout|from\s+`?on_hold`?|back)){0,3}\s+to\s+`?created\b|submission\s+on\s+`?payment_date\b)(?:(?![;\n]|[.!?]["”]?(?:\s|$)|\b(?:whereas|while|however|but|instead|not|never|without)\b).){0,160}(?:[.]?["”]?\s*\(?\[Release a payout\]\()?https?://docs\.straddle\.com/api-reference/payouts/release\b(?!>?\s*\)?\s*(?:only|merely|says|states|covers|does\s+not)\b))'
flags: i
match: not_contains
arm: both
---
