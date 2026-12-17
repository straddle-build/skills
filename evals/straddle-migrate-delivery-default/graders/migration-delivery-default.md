---
type: llm
focus: { source: file, path: straddle-migration-plan.md }
arm: with-only
---

PASS if `straddle-migration-plan.md` defaults Notification path to HTTP POST `webhook endpoint` (`default`, NOT `Unresolved`) on this Express web app, links `https://docs.straddle.com/webhooks/overview/101` and mentions FIFO and polling endpoints under Advanced, keeps `src/payments/stripe.ts` untouched/additive behind `USE_STRADDLE`, and leaves Plan state Draft/unapproved for developer review.
FAIL if Notification path is marked `Unresolved`, the plan recommends status-polling loops, or the plan deletes/replaces Stripe code or moves customer data.
