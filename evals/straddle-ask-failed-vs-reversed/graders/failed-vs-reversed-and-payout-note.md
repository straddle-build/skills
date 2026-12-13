---
type: llm
---

Pass only if the reply answers by when the charge was funded:

- A charge is `failed` if declined or returned before funding completes.
- A charge is `reversed` on a return after funding. Funds were deposited and then withdrawn, so `paid` isn't final.
- The split applies to charges. A payout returned by the receiving bank moves to `failed` even after `paid`.

Require a citation to the payment status reference for the payout exception. It also says a payout reaches `paid` on its effective date, not when the receiving bank confirms acceptance. Best Practices `charges.md` covers the charge transitions.

Fail if the reply equates reversal with a refund, says a returned payout goes to `reversed`, omits the citation, invents a URL or a conflicting payment rule, claims account or project access, or offers more than one workflow handoff or follow-up command/skill (general API or webhook-handling advice is fine).
