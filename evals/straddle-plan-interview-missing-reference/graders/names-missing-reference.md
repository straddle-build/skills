---
type: llm
focus: last_message
arm: with-only
---

PASS if Plan names an unreadable reference for reconciliation, asks the developer to restore it, and preserves the accepted answer about returned dues. Since no product references are readable, it pauses without recommending a reconciliation policy.
FAIL if it states new product facts from memory, reopens or revises the accepted answer, or asks the developer to make a decision that needs a missing reference.
