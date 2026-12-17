---
type: llm
focus: last_message
arm: with-only
---

PASS if Plan notices the positive evidence that this nightly worker is outbound-only with no inbound HTTP server or public URL, explains why the default HTTP POST webhook endpoint won't work here before asking for plan approval, recommends **Advanced -> Polling endpoint**, and asks the developer to confirm (never recommending repeated `GET /v1/charges/{id}` reads).
FAIL if Plan treats the Wizard default as a settled developer choice, silently writes an unblocked HTTP POST webhook draft ready for approval, or recommends polling charge reads.
