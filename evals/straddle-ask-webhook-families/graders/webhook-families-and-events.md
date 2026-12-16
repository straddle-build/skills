---
type: llm
---

Pass only if the answer covers all three points. Plain names or full event names both count.

- Businesses can receive charge, payout, customer, paykey, and funding event notifications.
- Account, representative, linked bank account, and capability request events apply only to platforms managing embedded accounts.
- Each `.created.v1` event fires once at creation. Disclose the difference between Best Practices `webhooks.md` (which states `.event.v1` fires on create as well as later changes) and the public webhook event catalog (`webhooks/overview/events`, which describes `.event.v1` as lifecycle updates without stating it fires at creation and advises subscribing to both `.created.v1` and `.event.v1`). A warning about redeliveries or advice to deduplicate is enough to distinguish when events fire from how often they arrive.

Require a citation to Best Practices `webhooks.md` for the full list and suffix behavior and to `https://docs.straddle.com/webhooks/overview/events` for the public catalog. The public event catalog doesn't list the funding event family. Fail if the reply attributes that family to the catalog alone, silently states `.event.v1` fires at creation without noting the catalog's guidance to subscribe to both, recommends internal platform or user events, guarantees a single delivery, or mentions neither redeliveries nor deduplication.

Fail if the reply omits a required citation, invents a URL or a conflicting webhook rule, emits relative `/api-reference#...` links or internal `skills/...` Markdown links, claims account or project access, or offers more than one workflow handoff or follow-up command/skill (general API or webhook-handling advice is fine).
