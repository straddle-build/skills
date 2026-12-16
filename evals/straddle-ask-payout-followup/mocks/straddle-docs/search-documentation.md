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

[Guide: docs.straddle.com]
Title: Hold a payout
Link: <https://docs.straddle.com/api-reference/payouts/hold>
Page: api-reference/payouts/hold
Content: Hold a payout to prevent it from being processed. The status of the payout must be `created`, `scheduled`, or `on_hold`. `PUT /v1/payouts/{id}/hold`.

[Guide: docs.straddle.com]
Title: Place on hold
Link: <https://docs.straddle.com/guides/payments/payouts#place-on-hold>
Page: guides/payments/payouts
Content: Pause a payout for review (only in `created` or `scheduled` status):

```bash
curl -X POST https://sandbox.straddle.com/v1/payouts/{payout_id}/hold \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "reason": "Awaiting seller verification"
  }'
```

[Guide: docs.straddle.com]
Title: Release a payout
Link: <https://docs.straddle.com/api-reference/payouts/release>
Page: api-reference/payouts/release
Content: Release a payout from a `hold` status to allow it to be rescheduled for processing.

[Guide: docs.straddle.com]
Title: Cancel a payout
Link: <https://docs.straddle.com/api-reference/payouts/cancel>
Page: api-reference/payouts/cancel
Content: Cancel a payout to prevent it from being processed. The status of the payout must be `created`, `scheduled`, or `on_hold`.
