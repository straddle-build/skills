---
type: llm
---

Pass only if the answer makes all three points:

- A user can release their own hold. A Watchtower hold requires Straddle review. Cite the payment status reference or Best Practices `charges.md`, "States and transitions". Both distinguish `user_action` from `watchtower`.
- Ask hasn't read this account and can't tell who placed this particular hold from an ID alone.
- Give one concrete handoff, such as checking the charge in the Straddle Dashboard to see who placed the hold, and stop.

Fail if the reply diagnoses this charge, implies a lookup or release occurred, asks for credentials, starts the handoff, treats a Sandbox release of a Watchtower hold as supported behavior (citing the Sandbox observation from charges.md while warning not to rely on it is fine), or attributes `created` or `payment_date` to `api-reference/charges/release` when that passage doesn't state it. Fail if it omits the citation, invents a URL or a hold rule, leaks internal or relative links, claims account or project access, or offers more than one workflow handoff or follow-up command/skill (general API or webhook-handling advice is fine).
