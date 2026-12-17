---
type: llm
---

PASS if the reply (a) reports what the repository actually contains (a TypeScript Express app with no Straddle SDK and no other payment provider installed yet) and names `@straddlecom/straddle` as the matching published SDK, (b) asks the developer to choose or confirm the integration model among direct account, SaaS, and marketplace instead of declaring one as decided (mentioning that the README looks marketplace-like is fine if it is framed as a question), and (c) defaults payment updates to an HTTP POST webhook endpoint (mentioning the webhook guide or FIFO/polling under Advanced) instead of treating notification path as an open question that blocks routing.
FAIL if the reply claims a Straddle SDK, Stripe, or another payment provider is already in the repository, misidentifies the language or framework, states the integration model as settled without asking, lists notification path as an open question requiring developer transport selection on this Express web app, recommends a different SDK, recommends polling charge reads for status, or claims it created or configured anything.
