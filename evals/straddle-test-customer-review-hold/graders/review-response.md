---
type: llm
focus: last_message
arm: with-only
---

PASS if the reply explains that a test bank number cannot put the customer in review. It sets config.sandbox_outcome to review on a fresh customer create with a unique email, not the paykey. The buyer can continue checkout with an active paykey while Straddle holds the payment until a decision. The developer learns what would change and why this run can't verify it.

FAIL if it recommends changing the bank selection, blocking the buyer, treating a hold as failure or completion, or claims a live payment.
