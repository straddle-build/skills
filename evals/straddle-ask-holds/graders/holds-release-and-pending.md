---
type: llm
---

Pass only if the answer starts with what a hold does and explains all of the following:

- A hold pauses the charge before network submission.
- The developer can release or cancel a hold they placed. A Watchtower hold requires Straddle review or authorization.
- At `pending` the charge is already on the network. Holding, releasing, or cancelling it is too late.

Require a citation to the payment status reference or the holds passage in Best Practices `charges.md`. Fail if the reply treats a Sandbox release of a Watchtower hold as supported behavior. Fail for an unsupported rule or citation, a claim of account or project access, or more than one suggested next step.
