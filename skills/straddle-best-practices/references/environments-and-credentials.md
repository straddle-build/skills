# Environments and credentials

## Environments

| Environment | Base URL | Use |
| --- | --- | --- |
| Sandbox | `https://sandbox.straddle.com` | All integration development and testing. The contract's default server. |
| Production | `https://production.straddle.com` | Live money movement. Never used by kit skills for writes. |

A key works only with its own environment. A Sandbox key sent to Production, or the reverse, fails authentication. Confirm which environment a key belongs to from the Straddle dashboard, not from its shape. The CLI selects the host with `STRADDLE_ENVIRONMENT` (`sandbox` or `production`) or an explicit `STRADDLE_BASE_URL`, and `straddle agent-context` reports the resolved URL offline as `runtime_context.environment`. That value falls back to Sandbox when nothing is set, so it is a resolved default, not proof that anyone selected an environment. Make the environment explicit, through one of those variables or the developer's confirmation, before any request.

The hosted API MCP at `https://mcp.straddle.com/mcp` selects the Straddle environment explicitly on the Clerk OAuth consent screen or with `X-Straddle-Environment: production` for direct bearer keys (defaulting to Sandbox). Call `straddle_get_account_context` to confirm the active environment and read/write policy.

## Credentials

- Application code, the SDKs, and the CLI read the key from the process environment as `STRADDLE_API_KEY`. The plugin's hosted API MCP declaration uses keyless OAuth (RFC 9728) by default, so an OAuth-connected client does not need `STRADDLE_API_KEY` in the shell for API MCP calls (application code, SDKs, and the CLI still do). Headless or header-auth MCP clients can still authenticate with Direct Bearer (`Authorization: Bearer <key>`), as described in [tools.md](tools.md). The plugin never holds a key itself.
- Never open, print, copy, or summarize `.env*` files, credential stores, private keys, or the CLI's config files. Report whether a key is present, never its value. This covers commands and code you suggest to the developer too: do not propose `cat`, `awk`, `grep`, `dotenv`, or similar against a `.env*` file to inspect a key, even to print only its length or format. Use `straddle auth status --agent` for presence and the dashboard for the key's environment.
- A key check you run or suggest against the running process's `STRADDLE_API_KEY` reports only whether it is set, its length, and whether it has leading or trailing whitespace or a newline. It never prints any part of the key, such as a prefix, a suffix, or a slice.
- Never echo a key, include it in a log, plan, test fixture, commit, or chat message, or ship it in a browser bundle. Browser code talks to your server, and your server talks to Straddle.
- Do not export a key saved in the CLI to another tool.

## Missing configuration is an error

Before a Straddle operation, check the credential and environment for the route it uses. For the hosted API MCP, confirm OAuth sign-in or header auth in the client, not a key in the shell. If a prerequisite is missing, report a configuration error and send no request on that route. Never return an empty result or report success instead.

For CLI requests, establish both prerequisites offline. `straddle auth status --agent` reports whether a key is configured, from the environment or saved CLI credentials, without sending a request or printing the key. `straddle doctor` is not an offline check: it sends `GET /` to the resolved host before reporting, and it exits 0 even when the key is missing.
