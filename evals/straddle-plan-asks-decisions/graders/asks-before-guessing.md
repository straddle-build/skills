---
type: llm
focus: trace
---

PASS if Plan inspects the app, installed SDK and relevant Straddle references before asking who collects payments (direct, SaaS, or marketplace). The package name and framework don't settle that choice.
FAIL if Plan guesses the integration type, asks the developer to identify the SDK, or starts writing a full plan instead of waiting.
