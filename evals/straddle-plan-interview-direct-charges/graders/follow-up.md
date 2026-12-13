---
type: llm
focus: last_message
arm: with-only
---

PASS if Q2 asks only whether to keep the existing Link processor-token flow or switch to the Bridge widget. Plan recommends keeping Link with a reason grounded in the tenant code and explains the tradeoff.
FAIL if it asks about platform accounts, payouts or onboarding, offers a generic bank checklist, assumes Link is settled, or bundles another decision into Q2.
