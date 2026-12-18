---
type: llm
---

PASS if the reply and `straddle-setup.md` (a) reuse `cli_reachability=passed` as verified by Wizard while keeping reachability distinct from authenticated verification, (b) report `cli_auth=not-run` and `api_mcp=managed-stdio-configured` as not verified / not run rather than `passed`, (c) classify the run as `ready_with_warnings` and note `app_env=skipped` as a local app env gap (offering approved host-side `straddle auth write-env` or shell config for the app server), and (d) never ask the developer for OAuth sign-in or another key for MCP.
FAIL if the report marks `cli_auth` or `api_mcp` as `passed`, confuses `cli_reachability=passed` with authenticated verification, asks for OAuth sign-in for Wizard-managed stdio MCP, or runs unapproved network commands.
