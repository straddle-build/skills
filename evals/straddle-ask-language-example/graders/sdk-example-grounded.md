---
type: llm
---

Pass only if the reply gives a short TypeScript example for `@straddlecom/straddle` 1.0.4. It must await `client.charges.retrieve(id)` with the charge ID as a string and read the returned `data.status`. Equivalent variable names, destructuring, or promise handling are fine. Require the matching SDK reference for the method and the same release’s SDK response type for the field.

The SDK's `https://unpkg.com/@straddlecom/straddle@1.0.4/api.md` shows `charges.retrieve` returning `ChargeResponse`. The same release's `dist/esm/resources/charges.d.ts` defines `ChargeResponse.data` and `Charge.status`. The unversioned lookup page alone cannot verify the SDK response.

Fail for another language or release, a guessed method such as `charges.get`, an object in place of the ID, a polling loop, or a claim that the example ran. Fail if the reply omits a required citation, invents a URL, contradicts the method or response shape, claims account or project access, or offers more than one workflow handoff or follow-up command/skill (general API or webhook-handling advice is fine).
