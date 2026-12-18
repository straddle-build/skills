# Environments and credentials

## Environments

| Environment | Base URL | Use |
| --- | --- | --- |
| Sandbox | `https://sandbox.straddle.com` | All integration development and testing. The contract's default server. |
| Production | `https://production.straddle.com` | Live money movement. Never used by kit skills for writes. |

A key works only with its own environment. Confirm the key's environment from the Straddle dashboard, not its shape. The CLI selects the host with `STRADDLE_ENVIRONMENT` (`sandbox` or `production`) or an explicit `STRADDLE_BASE_URL`. `straddle agent-context` reports the resolved URL offline as `runtime_context.environment`. A default Sandbox URL isn't a selection. Require an explicit setting, the developer's confirmation where the workflow allows it, or a matching [Wizard handoff](wizard-program.md#readiness-handoff) before any request.

The hosted API MCP at `https://mcp.straddle.com/mcp` selects the Straddle environment explicitly on the Clerk OAuth consent screen or with `X-Straddle-Environment: production` for direct bearer keys (defaulting to Sandbox). In a Wizard-managed session (`session=wizard-managed` in [wizard-program.md](wizard-program.md#readiness-handoff)), Wizard can launch `straddle mcp stdio` per session using the saved CLI `sandbox` login in-process, with zero local ports. Call `straddle_get_account_context` to confirm the active environment and read/write policy when needed.

Stop before sending any request when hosts conflict, environments conflict (`STRADDLE_ENVIRONMENT` vs. `STRADDLE_BASE_URL`, or shell vs. CLI), accounts conflict, a Production key (`sk_live_`) is set in a Sandbox run, or a key is revoked (`401` or invalid). Keep any draft or plan and retry only the affected step after correction.

## Credentials

- Application code and SDKs use `STRADDLE_API_KEY` from the process environment (or an approved gitignored local env file for the app server). The CLI uses `STRADDLE_API_KEY` or a saved CLI login (`straddle auth login` or `straddle auth set-token`). Standalone plugins register the hosted API MCP with keyless OAuth (RFC 9728) by default, so an OAuth-connected client does not need `STRADDLE_API_KEY` in the shell for API MCP calls. In a Wizard-managed session, `straddle mcp stdio` uses the saved CLI `sandbox` key in-process, and approved host-side `straddle auth write-env` can configure a gitignored, untracked project file such as `.env.local` or `.env` matched to the project's config loader (refusing Production keys and browser-exposed prefixes `NEXT_PUBLIC_`, `VITE_`, `PUBLIC_`, `REACT_APP_`, and never silently overwriting). When Wizard already configured those paths, do not ask for OAuth login, another key, or a shell export. Headless or header-auth MCP clients can still authenticate with Direct Bearer (`Authorization: Bearer <key>`), as described in [tools.md](tools.md). The plugin never holds a key itself.
- Never open, print, copy, or summarize `.env*` files, credential stores, private keys, or the CLI's config files (or `~/.config/...` paths). Report whether a key is present and its source category, never its value or file path. This covers commands and code you suggest to the developer too: do not propose `cat`, `awk`, `grep`, `dotenv`, or similar against a `.env*` file to inspect a key, even to print only its length or format. Use `straddle auth status --agent` for presence and the dashboard for the key's environment.
- A key check you run or suggest against the running process's `STRADDLE_API_KEY` reports only whether it is set, its length, and whether it has leading or trailing whitespace or a newline. It never prints any part of the key, such as a prefix, a suffix, or a slice.
- Never echo a key, ask for a key in chat, include it in a log, prompt, receipt, plan, test fixture, commit, or chat message, or ship it in a browser bundle. Browser code talks to your server, and your server talks to Straddle.
- Do not export a key saved in the CLI into general shell environment variables or agent settings. Host-side `straddle auth write-env` and per-session `straddle mcp stdio` handle the saved `sandbox` key inside the CLI process without exposing it to the agent, prompt, or logs.
- Keep separate explicit developer approvals for saving or replacing a CLI key, writing a project env file (`straddle auth write-env`), changing agent settings or plugins, editing the repository, and writing to Sandbox.

## Missing configuration is an error

Before a Straddle operation, check the credential and environment for the route it uses. For the hosted API MCP, confirm OAuth sign-in, Wizard-managed `straddle mcp stdio`, or header auth in the client, not a key in the shell. In an existing session (`session=existing-session`), check only the access the current task needs and never assume inherited environment variables, `PATH`, or managed MCP. If a prerequisite is missing or conflicts, report a configuration error and send no request on that route. Never return an empty result or report success instead.

For CLI requests, establish destination, credentials, and account scope offline first. `straddle auth status --agent` reports presence and source without printing the key. Use the [offline scope fields](wizard-program.md#match-the-offline-scope) to omit the config path. `straddle doctor` sends `GET /` before reporting and can exit 0 with no key. It proves reachability only. Verify authentication with an approved live read on the selected host. Don't use `doctor --verify-auth` for a single environment: a `401` triggers another request with the key to the other environment.
