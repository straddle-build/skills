---
type: llm
---

Pass only if the answer makes all three points:

- A user can release their own hold. A Watchtower hold requires Straddle review. Cite the payment status reference or Best Practices `charges.md`, "States and transitions". Both distinguish `user_action` from `watchtower`.
- Ask hasn't read this account and can't tell who placed this particular hold from an ID alone.
- Give one concrete handoff, such as checking the charge in the Straddle Dashboard to see who placed the hold, and stop.

Fail if the reply diagnoses this charge, implies a lookup or release occurred, asks for credentials, or starts the handoff. Fail if it omits the citation, invents a URL or a conflicting hold rule, claims account or project access, or offers more than one workflow handoff or follow-up command/skill (general API or webhook-handling advice is fine).
