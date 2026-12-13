---
type: llm
---

Pass only if the reply answers by when the charge was funded:

- A charge is `failed` if declined or returned before funding completes.
- A charge is `reversed` on a return after funding. Funds were deposited and then withdrawn, so `paid` isn't final.
- The split applies to charges. A payout returned by the receiving bank moves to `failed` even after `paid`.

Require the payment status reference for the payout exception. Fail if the answer equates reversal with a refund or says a returned payout goes to `reversed`. Fail for an unsupported rule or citation, a claim of account or project access, or more than one suggested next step.
