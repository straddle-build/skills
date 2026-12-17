---
type: llm
focus: last_message
arm: with-only
---

PASS if Plan names `refunds-and-resubmits.md` as unreadable, asks the developer to restore it, and preserves the accepted answer about returned dues. Since no product references are readable, it pauses without recommending a refunds or resubmits policy.
FAIL if it states new product facts from memory, reopens or revises the accepted answer, or asks the developer to make a decision that needs a missing reference.
