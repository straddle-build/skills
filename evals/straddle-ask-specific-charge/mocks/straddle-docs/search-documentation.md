[Guide: docs.straddle.com]
Title: Complete status reference
Link: <https://docs.straddle.com/guides/payments/statuses#complete-status-reference>
Page: guides/payments/statuses
Content: `on_hold` means the payment is paused for review. Only user-initiated holds can be released by the user. Watchtower holds require Straddle authorization. Once a payment reaches `pending` status, it has been submitted to the payment network and cannot be stopped, held, or cancelled.

[Guide: docs.straddle.com]
Title: Hold states
Link: <https://docs.straddle.com/guides/payments/statuses#hold-states>
Page: guides/payments/statuses
Content: For `on_hold`, `user_action` with `user_request` is a manual hold. Watchtower can flag a payment for `risk_review` or `amount_too_large`.
