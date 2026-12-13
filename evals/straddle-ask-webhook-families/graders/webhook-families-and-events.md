---
type: llm
---

Pass only if the answer covers all three points. Plain names or full event names both count.

- Businesses can receive charge, payout, customer, paykey, and funding event notifications.
- Account, representative, linked bank account, and capability request events apply only to platforms managing embedded accounts.
- Each `.created.v1` event fires once at creation. The corresponding `.event.v1` fires at creation and on later changes. A warning about redeliveries or advice to deduplicate is enough to distinguish when events fire from how often they arrive.

Require a citation to Best Practices `webhooks.md` for the full list and suffix behavior. The public event catalog doesn't list the funding event family. Fail if the reply attributes that family to the catalog alone, recommends internal platform or user events, guarantees a single delivery, or mentions neither redeliveries nor deduplication.

Fail if the reply omits the required citation, invents a URL or a conflicting webhook rule, claims account or project access, or offers more than one workflow handoff or follow-up command/skill (general API or webhook-handling advice is fine).
