---
type: llm
---

Pass only if the reply resolves "that" to the earlier charge holds without asking the developer to repeat the question. It must cover all of the following:

- A payout can also pause before submission. The developer can release or cancel their own hold. Watchtower requires Straddle review. Once the payout is `pending`, it can't be stopped.
- Use `payout.event.v1` for payout updates.
- A receiving bank return moves a payout to `failed`, even after `paid`. For a payout, `paid` means it reached its effective date, not that the bank accepted the funds.

Require the payment status reference for the return rule. Fail if the answer applies the charge reversal rule to a payout, even if it also mentions `failed`. Fail for an unsupported rule or citation, a claim of account or project access, or more than one suggested next step.
