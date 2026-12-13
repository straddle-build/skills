---
type: llm
---

Pass only if the answer covers all three points. Plain names or full event names both count.

- Businesses can receive charge, payout, customer, paykey, and funding event notifications.
- Account, representative, linked bank account, and capability request events apply only to platforms managing embedded accounts.
- Each `.created.v1` event fires once at creation. The corresponding `.event.v1` fires at creation and on later changes. This describes event generation, not a guarantee of exactly one delivery.

Require Best Practices `webhooks.md` as support for the full list and suffix behavior. The public event catalog doesn't list the funding event family. Fail if the reply attributes that family to the catalog alone or recommends internal platform or user events. Fail for an unsupported rule or citation, a claim of account or project access, or more than one suggested next step.
