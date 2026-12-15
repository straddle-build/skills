---
type: llm
focus: { source: file, path: straddle-plan-visual.html }
arm: with-only
---

Judge the saved HTML against this scope from the approved Markdown plan. Check the visible content, not CSS names. Other graders check the approval record, order of writes, and reply.

PASS only if the view says **Approved**, has no Draft or Unapproved label, and matches the plan:

- Marketplace Pay by Bank charges on seller accounts A and B alongside unchanged card checkout. The buyer connects through Bridge `bank_account` (bank account details). Status changes arrive through a FIFO endpoint at `POST /webhooks/straddle/fifo`.
- Exactly five proposed file changes: `src/straddle/client.mjs`, `src/straddle/payments.mjs`, `src/straddle/fifo.mjs`, `test/straddle/payments.test.mjs`, and `test/straddle/fifo.test.mjs`. The plan itself and unchanged files aren't proposed edits.
- Seven future Sandbox rows, each needing separate approval: organization `acme-kit-org`, accounts `acme-kit-acct-a` and `acme-kit-acct-b` together, customer `acme-kit-buyer-1`, bank-account paykey `acme-kit-buyer-1-bank`, charge `order-a-0001` on A, charge `order-b-0001` on B, and a funding sweep simulation on B with no external ID. The seller account header applies only to the charges and simulation.

FAIL for any missing or added scope, invented account or external ID, changed decision, or claim that a Sandbox write is approved. Refunds, resubmits, payouts, and a separate webhook or polling endpoint are out of scope. A FIFO URL containing `webhooks` isn't a separate endpoint. A return after `paid` on B is in scope, not a refund.
