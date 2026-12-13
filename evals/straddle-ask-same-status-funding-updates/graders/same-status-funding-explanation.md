---
type: llm
---

Pass only if the answer explains the new event and how to handle it:

- Linking the payment to a funding event changes `funding_ids` and can emit another `charge.event.v1` or `payout.event.v1` with a new event ID but unchanged status. Cite the payment section of the webhook event catalog.
- Deduplicate redeliveries by `event_id`. Keep the funding update, but don't repeat fulfillment for the same charge and status.
- Distinguish the handling advice from the event definition. Order status changes by `status_details.changed_at` with `updated_at` as the fallback, not by arrival order. Accept either Best Practices `webhooks.md` or `receiving-webhooks.md` for this guidance.

Fail if the reply treats every distinct ID as a status transition, discards all same-status events, omits a required citation, invents a URL or a conflicting payment rule, claims account or project access, or suggests more than one next step. The requested handling advice is part of the answer, not a set of optional next steps.
