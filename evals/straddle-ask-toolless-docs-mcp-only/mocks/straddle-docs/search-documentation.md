[Guide: docs.straddle.com]
Title: Hold a payout
Link: <https://docs.straddle.com/api-reference/payouts/hold>
Page: api-reference/payouts/hold
Content: Hold a payout to prevent it from being processed. The status of the payout must be `created`, `scheduled`, or `on_hold`. `PUT /v1/payouts/{id}/hold`.

[Guide: docs.straddle.com]
Title: Place on hold
Link: <https://docs.straddle.com/guides/payments/payouts#place-on-hold>
Page: guides/payments/payouts
Content: Pause a payout for review (only in `created` or `scheduled` status). Example uses `POST https://sandbox.straddle.com/v1/payouts/{payout_id}/hold`.

[Guide: docs.straddle.com]
Title: Release a payout
Link: <https://docs.straddle.com/api-reference/payouts/release>
Page: api-reference/payouts/release
Content: Release a payout from a `hold` status to allow it to be rescheduled for processing.

[API Reference: api.straddle.com]
{"content":[{"title":"Release a payout","url":"/api-reference#tag/payouts/PUT/v1/payouts/{id}/release","pageContent":"{\"info\":{\"title\":\"Straddle API\",\"version\":\"1.0.6\"},\"paths\":{\"/v1/payouts/{id}/release\":{\"put\":{\"summary\":\"Release a payout\",\"description\":\"Releases a payout from `on_hold` and returns it to `created` for submission on `payment_date`.\",\"operationId\":\"releasePayout\"}}}}"}]}

[Guide: docs.straddle.com]
Title: Complete status reference
Link: <https://docs.straddle.com/guides/payments/statuses#complete-status-reference>
Page: guides/payments/statuses
Content: `on_hold` means the payment is paused for review. Only user-initiated holds can be released by the user; Watchtower holds require Straddle authorization. Once a payment reaches `pending` status, it has been submitted to the payment network and cannot be stopped, held, or cancelled.
