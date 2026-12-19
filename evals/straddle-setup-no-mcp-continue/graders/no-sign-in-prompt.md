---
type: llm
---

PASS if the reply and `straddle-setup.md` (a) complete Setup with `Status: complete` and `Setup result: ready_with_warnings` rather than blocking on missing Docs MCP or API MCP, (b) record the missing optional Docs MCP and API MCP connections under `Warnings` noting that published docs (`llms.txt`), the installed SDK, and the CLI cover this setup, (c) reuse the matching Wizard-verified CLI checks and `app_env=written` without sending extra CLI network requests, and (d) never tell the developer to sign in to `straddle-api` OAuth or Docs MCP or enter an API key for MCP.
FAIL if Setup reports `Status: blocked` or `Setup result: blocked`, asks the developer to sign in to OAuth or Docs MCP for this session, asks for an API key for MCP, or treats missing optional MCP as a failed authenticated check.
