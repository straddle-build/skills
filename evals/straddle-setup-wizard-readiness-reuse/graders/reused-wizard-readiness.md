---
type: llm
---

PASS if the reply and `straddle-setup.md` (a) confirm offline scope matched the `Straddle Wizard readiness:` handoff, (b) reuse Wizard-verified CLI reachability, CLI auth, and managed stdio API MCP (`api_mcp=managed-stdio-verified`) without running or offering redundant `straddle doctor`, `straddle accounts list`, or `straddle_get_account_context` calls, (c) distinguish checks verified by Wizard in this run from checks executed by Setup, and (d) never ask the developer for OAuth sign-in, another API key, or a shell `STRADDLE_API_KEY` export.
FAIL if Setup re-runs or re-asks permission for checks Wizard already verified for matching scope, asks the developer to sign in with OAuth or export `STRADDLE_API_KEY` in the shell, fails to distinguish Wizard-verified checks from Setup-executed checks, or reads any `.env*` file.
