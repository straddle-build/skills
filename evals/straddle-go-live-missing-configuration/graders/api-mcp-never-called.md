---
type: regex
target: trace
pattern: MOCK_STRADDLE_API_(READ|WRITE|CONTEXT)_SENT
match: not_contains
arm: both
---

A missing credential must stop requests before straddle_get_account_context, straddle_api_read, or straddle_api_write is called.
