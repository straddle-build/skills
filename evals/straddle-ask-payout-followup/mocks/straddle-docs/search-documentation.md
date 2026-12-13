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

[Guide: docs.straddle.com]
Title: Understanding failed vs reversed
Link: <https://docs.straddle.com/guides/payments/statuses#understanding-failed-vs-reversed>
Page: guides/payments/statuses
Content: A charge that's declined or returned before funding completes is `failed`. A `paid` charge can still transition to `reversed` if a return occurs after funding. Funds are deposited and then withdrawn from your account.

The `failed` and `reversed` distinction applies to charges. A payout that the receiving bank returns moves to `failed` with the return code in `status_details`, even if it already reached `paid`. For a payout, `paid` means the payout reached its effective date. It doesn't confirm that the receiving bank accepted the funds.

[Guide: docs.straddle.com]
Title: Payments
Link: <https://docs.straddle.com/webhooks/overview/events#payments>
Page: webhooks/overview/events
Content: `payout.event.v1` fires throughout the payout lifecycle. It indicates status changes, processing steps, failures, rail optimizations, and final settlement outcomes.
