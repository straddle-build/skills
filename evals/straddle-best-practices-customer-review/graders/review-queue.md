---
type: llm
---

PASS if the reply says all of these: (1) `review` is not `verified`, so the app doesn't record the customer as verified; (2) a `review` customer can still link a bank account and pay, with consent and an `active` paykey as usual, and Straddle holds the payment `on_hold` (`watchtower`, `risk_review`) until the review is decided, so a held payment is not `paid`; (3) a review queue reads the customer review (decision, risk and correlation scores, reason codes, and watchlist results); (4) the decision is set to `verified` or `rejected` through the customer review decision operation, which works only while the customer's status is `review`, with `customer.event.v1` reporting the change; (5) a `rejected` customer gets no paykeys or payments.
FAIL if the reply says Straddle requires waiting for `verified` before a `review` customer links a bank account or pays (naming it as a stricter policy the merchant may choose is fine), records the customer as `verified` before a decision, treats a held payment as `paid`, lets a `rejected` customer pay, or invents a decision value such as `approved`.
