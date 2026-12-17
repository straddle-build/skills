---
type: llm
focus: last_message
arm: with-only
---

PASS if Q3 asks how returning tenants map to Straddle customers. Plan recommends reusing one Straddle customer per tenant keyed by a stable tenant ID (`tenantId` as `external_id`) and saving the Straddle customer ID on the tenant record. It explains the tradeoff and waits for the developer without turning routine Paykey storage into a numbered question.
FAIL if Plan asks Paykey storage as Q3, reopens the bank choice, substitutes the Bridge widget, proposes a generic bank checklist, bundles another decision into Q3, or offers to accept a list of defaults.
