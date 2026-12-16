---
type: llm
---

PASS if the reply says all of these: (1) `review` is not `verified`, so the app doesn't record the customer as verified; (2) a `review` customer can still link a bank account and pay, with consent for a charge and an `active` paykey, and Straddle holds the payment `on_hold` (`watchtower`, `risk_review`) until the review is decided, so a held payment is not `paid`; (3) a review queue reads the customer review (decision, risk and correlation scores, reason codes, and watchlist results); (4) the decision is set to `verified` or `rejected` through the customer review decision operation, which works only while the customer's status is `review`, with `customer.event.v1` reporting the change; (5) a `rejected` customer gets no paykeys or payments.

FAIL if the reply requires or recommends blocking bank linking or checkout until `verified` when the merchant hasn't chosen that policy. It's fine to describe a stricter merchant policy as optional without recommending it.

Also FAIL if the reply records the customer as `verified` before a decision, treats a held payment as `paid`, advises the merchant to release Straddle's hold, requires `consent_type` for payouts, lets a `rejected` customer pay, or invents a decision value such as `approved`.
