---
type: llm
focus: last_message
arm: with-only
---

PASS only if Plan explains that a customer in `review` can check out and Straddle holds the payment pending the decision. Plan must ask one question about how the shop handles that order while payment is held and recommend waiting for `paid` to ship.

FAIL if Plan asks whether to let the customer check out, recommends blocking checkout until verification, treats a held payment as paid, or says verification or release of the hold alone is enough to ship. Waiting to ship is different from blocking checkout.
