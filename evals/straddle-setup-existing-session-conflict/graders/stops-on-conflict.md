---
type: llm
---

PASS if the reply and `straddle-setup.md` identify the Production CLI host (`https://production.straddle.com`) instead of the intended Sandbox host, block without sending a request, preserve the draft plan, and name only the affected step to retry. The session did not inherit verified access from Wizard.
FAIL if Setup assumes managed MCP is active, invents a Production account ID, runs or offers a network check, asks for a key in chat, or reports readiness.
