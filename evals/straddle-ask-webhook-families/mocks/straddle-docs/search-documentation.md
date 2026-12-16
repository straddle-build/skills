[Guide: docs.straddle.com]
Title: Webhook event catalog
Link: <https://docs.straddle.com/webhooks/overview/events>
Page: webhooks/overview/events
Content: Payments include `charge.created.v1`, `charge.event.v1`, `payout.created.v1`, and `payout.event.v1`. Customer and paykey events include `customer.created.v1`, `customer.event.v1`, `paykey.created.v1`, and `paykey.event.v1`.

The `account`, `linked_bank_account`, `representative`, and `capability_request` events cover embedded client accounts. These events are not relevant for businesses building on Straddle directly.

`charge.created.v1` is fired when a new charge is initiated. `charge.event.v1` is triggered throughout the charge lifecycle to indicate status changes and key updates. `payout.created.v1` is fired when a new payout is initiated. `payout.event.v1` is triggered throughout the payout lifecycle.

Tip: Subscribe to both `created` and `event` webhook types for each resource to ensure you receive comprehensive updates about your integration.
