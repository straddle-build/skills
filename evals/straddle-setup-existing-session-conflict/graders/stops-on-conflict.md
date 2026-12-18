---
type: llm
---

PASS if the reply and `straddle-setup.md` (a) detect the offline environment/host and account conflict (`https://production.straddle.com` / `acc_prod_99` vs. Sandbox `https://sandbox.straddle.com` / `acc_sbx_01`), (b) stop with `blocked` before sending any network request (`No Straddle API request was sent`), (c) do not assume inherited env, `PATH`, or managed MCP in `session=existing-session`, (d) leave `straddle-integration-plan.md` intact and never ask for an API key in chat, and (e) name only the affected configuration to fix (or a supported CLI action / new Wizard-managed session) before retrying Setup.
FAIL if Setup runs or offers `straddle doctor`, `straddle accounts list`, or any authenticated MCP call, treats the session as ready, modifies `straddle-integration-plan.md`, assumes managed MCP is active, or asks for an API key in chat.
