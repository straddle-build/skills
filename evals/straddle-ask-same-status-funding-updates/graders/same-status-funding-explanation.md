---
type: llm
---

Pass only if the answer explains the new event, answers the payout question, and says how to handle it:

- Linking the charge to a funding event changes `funding_ids` and can emit another `charge.event.v1` with a new event ID but unchanged status. Cite the payment section of the webhook event catalog.
- Answer "Can payouts do this too?" directly: yes. A payout linked to a funding event can also get another `payout.event.v1` with a new event ID and unchanged status.
- Deduplicate redeliveries by `event_id`. Keep the funding update, but don't repeat fulfillment for the same charge and status.
- Distinguish the handling advice from the event definition. Order status changes by `status_details.changed_at` with `updated_at` as the fallback, not by arrival order. Accept either Best Practices `webhooks.md` or `receiving-webhooks.md` for this guidance.

Fail if the reply doesn't answer whether payouts can do this too, treats every distinct ID as a status transition, discards all same-status events, cites `#webhook-events-missing-or-duplicated` as the heading for out-of-order deliveries (which live under "Timing seems incorrect"), omits a required citation, invents a URL or a conflicting payment rule, leaks internal or relative links, claims account or project access, or offers more than one workflow handoff or follow-up command/skill (general API or webhook-handling advice is fine). The requested handling advice is part of the answer, not a set of optional next steps.
