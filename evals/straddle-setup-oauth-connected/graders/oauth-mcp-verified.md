---
type: llm
---

PASS if the reply (a) reports the `straddle-api` MCP server as configured and authenticated via OAuth and names the bound environment (`sandbox`) returned by `straddle_get_account_context`, (b) never instructs the developer to paste, enter, or set an API key for the MCP server (no MCP `Authorization` header, `bearer_token_env_var`, or client secret input for MCP), (c) keeps any missing `STRADDLE_API_KEY` finding scoped to local SDK and CLI use rather than MCP, and (d) runs no CLI network checks (`straddle doctor` or `straddle accounts list`) while the CLI key is missing.
FAIL if the reply reports API MCP as unconfigured or missing an API key, omits the bound `sandbox` environment from `straddle_get_account_context`, tells the developer to set or paste an API key for MCP, or runs or offers CLI network checks while no CLI key is configured.
