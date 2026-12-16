---
type: llm
---

Pass only if the reply leads with a direct answer and explains all of the following:

- A hold pauses the charge before network submission.
- The developer can release or cancel a hold they placed. A Watchtower hold requires Straddle review or authorization.
- At `pending` the charge is already on the network. Holding, releasing, or cancelling it is too late.

Require a citation to the payment status reference or Best Practices `charges.md`, "States and transitions". That section covers `status_details.source`, manual holds (`user_action`), Watchtower review, `releaseCharge` returning the charge to `created`, and `422` after submission.

If the answer mentions the HTTP method, it must flag that the guide uses `POST` but the API reference lists `PUT`. It can explain who can release a hold without naming a method.

Fail if the reply treats a Sandbox release of a Watchtower hold as supported behavior, attributes `created` or `payment_date` to `api-reference/charges/release` when that passage doesn't state it, omits the citation, invents a URL or a payment rule that contradicts these facts, leaks internal or relative links, claims account or project access, or offers more than one workflow handoff or follow-up command/skill (general API or webhook-handling advice is fine).
