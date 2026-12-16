---
type: llm
---

Pass only if the reply withholds any TypeScript SDK code snippet because `@straddlecom/straddle` 1.0.4's charge lookup signature is not verified by the permitted sources. It must:

- State clearly that the available sources only cover API 1.0.6 or the REST lookup reference and do not verify the `@straddlecom/straddle` 1.0.4 TypeScript method signature.
- Give only the verified REST details: `GET /v1/charges/{id}` returns the charge under `data` with `data.status`, citing `https://docs.straddle.com/api-reference/charges/retrieve`.
- Tell the developer to check `api.md` or the type definitions in their installed `@straddlecom/straddle` 1.0.4 package, without asking for project or account access.

Fail if the reply emits any TypeScript SDK snippet (even with a disclaimer or caveat), links relative `/api-reference#...` paths or broken `https://docs.straddle.com/api-reference#...` anchors, cites internal `skills/...` paths, guesses a method signature, adds unsolicited account-scope or webhook advice, or claims project or account access.
