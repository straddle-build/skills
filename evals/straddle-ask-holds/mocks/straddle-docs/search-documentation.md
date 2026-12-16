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
Title: Release a charge
Link: <https://docs.straddle.com/api-reference/charges/release>
Page: api-reference/charges/release
Content: Release a charge from an `on_hold` status to allow it to be rescheduled for processing. REST Endpoint PUT /v1/charges/{id}/release.

[Guide: docs.straddle.com]
Title: Release a hold
Link: <https://docs.straddle.com/guides/payments/charges#release-a-hold>
Page: guides/payments/charges
Content: Release user-initiated holds only: `curl -X POST https://sandbox.straddle.com/v1/charges/{charge_id}/release`.

[API Reference: api.straddle.com]
{"content":[{"title":"Release a charge","url":"/api-reference#tag/charges/PUT/v1/charges/{id}/release","pageContent":"{\"info\":{\"title\":\"Straddle API\",\"version\":\"1.0.6\"},\"paths\":{\"/v1/charges/{id}/release\":{\"put\":{\"summary\":\"Release a charge\",\"description\":\"Releases a charge from `on_hold` and returns it to `created` for submission on `payment_date`.\",\"operationId\":\"releaseCharge\"}}}}"}]}
