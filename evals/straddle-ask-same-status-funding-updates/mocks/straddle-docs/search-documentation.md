[Guide: docs.straddle.com]
Title: Payments
Link: <https://docs.straddle.com/webhooks/overview/events#payments>
Page: webhooks/overview/events
Content: `charge.event.v1` and `payout.event.v1` are also sent when a payment is linked to a funding event and its `funding_ids` change. These events have their own webhook ID and can carry the same status as the previous event, so make your handler safe to run more than once for the same status.

[Guide: docs.straddle.com]
Title: Webhook events missing or duplicated
Link: <https://docs.straddle.com/guides/resources/sandbox-paybybank#webhook-events-missing-or-duplicated>
Page: guides/resources/sandbox-paybybank
Content: ## Troubleshooting

### Timing seems incorrect

Symptoms:

- Webhooks arrive out of order

Solutions:

1. Network latency can affect webhook delivery order
2. Use webhook event timestamps, not arrival time, for sequencing

### Webhook events missing or duplicated

Symptoms:

- Expected webhooks don't arrive
- Receiving duplicate webhook events
