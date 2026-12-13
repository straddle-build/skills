[Guide: docs.straddle.com]
Title: Payments
Link: <https://docs.straddle.com/webhooks/overview/events#payments>
Page: webhooks/overview/events
Content: `charge.event.v1` and `payout.event.v1` are also sent when a payment is linked to a funding event and its `funding_ids` change. These events have their own webhook ID and can carry the same status as the previous event, so make your handler safe to run more than once for the same status.
