# Environments and credentials

## Environments

| Environment | Base URL | Use |
| --- | --- | --- |
| Sandbox | `https://sandbox.straddle.com` | All integration development and testing. The contract's default server. |
| Production | `https://production.straddle.com` | Live money movement. Never used by kit skills for writes. |

A key works only with its own environment. Confirm the key's environment from the Straddle dashboard, not its shape. The CLI selects the host with `STRADDLE_ENVIRONMENT` (`sandbox` or `production`) or an explicit `STRADDLE_BASE_URL`. `straddle agent-context` reports the resolved URL offline as `runtime_context.environment`. A default Sandbox URL isn't a selection. Require an explicit setting, the developer's confirmation where the workflow allows it, or a matching [Wizard handoff](wizard-program.md#readiness-handoff) before any request.

The hosted API MCP at `https://mcp.straddle.com/mcp` selects the Straddle environment explicitly on the Clerk OAuth consent screen or with `X-Straddle-Environment: production` for direct bearer keys (defaulting to Sandbox). In a Wizard-managed session (`session=wizard-managed` in [wizard-program.md](wizard-program.md#readiness-handoff)), Wizard can launch `straddle mcp stdio` per session with zero open TCP ports: Sandbox reads the saved CLI `sandbox` slot in-process (never ask about OAuth sign-in), and explicit Production read sessions require `straddle mcp stdio --env production`, read ONLY the `production` slot (no sandbox fallback), and send `X-Straddle-Environment: production` (masked read-only; `straddle_api_write` omitted and rejected server-side). Neither a saved CLI key nor a list of MCP tools proves the MCP connection works for the selected account. Call `straddle_get_account_context` to confirm the active environment and read/write policy when the task uses API MCP and verification is still needed.

Stop before sending any request when hosts conflict, environments conflict (`STRADDLE_ENVIRONMENT` vs. `STRADDLE_BASE_URL`, or shell vs. CLI), accounts conflict, a Production key (`sk_live_`) is set in a Sandbox run, or authentication fails (`401` or invalid credential). Keep any draft or plan and retry only the affected step after correction.

## Credentials

- Application code and SDKs use `STRADDLE_API_KEY` from the process environment or an approved gitignored local env file for the app server. The CLI uses `STRADDLE_API_KEY` or a saved CLI login (`straddle auth login` or `straddle auth set-token`).
- Standalone plugins default to keyless OAuth (RFC 9728), and desktop and web apps use OAuth for API MCP. An OAuth-connected agent can complete a supported account read without a local `STRADDLE_API_KEY`. Never report OAuth as SDK access or ask the developer to authenticate MCP again. In standalone terminal clients, honor explicitly configured Direct Bearer auth (`Authorization: Bearer <key>`), never overwrite an existing connection, and never copy a saved CLI key into another session. Docs MCP stays public. The plugin never holds a key itself.
- When the next step runs the developer's app and the server lacks credentials, offer [Sandbox app configuration](#sandbox-app-configuration). When Wizard already configured the required routes, don't ask for OAuth login, another key, or a shell export.
- Never open, print, copy, or summarize `.env*` files, credential stores, private keys, or the CLI's config files (or `~/.config/...` paths). Report whether a key is present and its source category, never its value or file path. This covers commands and code you suggest to the developer too: do not propose `cat`, `awk`, `grep`, `dotenv`, or similar against a `.env*` file to inspect a key, even to print only its length or format. Use `straddle auth status --agent` for presence and the dashboard for the key's environment.
- A key check you run or suggest against the running process's `STRADDLE_API_KEY` reports only whether it is set, its length, and whether it has leading or trailing whitespace or a newline. It never prints any part of the key, such as a prefix, a suffix, or a slice.
- Never echo a key, ask for a key in chat, include it in a log, prompt, receipt, plan, test fixture, commit, or chat message, or ship it in a browser bundle. Browser code talks to your server, and your server talks to Straddle.
- Do not export a key saved in the CLI into general shell environment variables or agent settings. Host-side `straddle auth write-env` and per-session `straddle mcp stdio` handle saved credentials inside the CLI process without exposing them to the agent, prompt, or logs.
- Keep separate explicit developer approvals for saving or replacing a CLI key, writing a project env file (`straddle auth write-env`), changing agent settings or plugins, editing the repository, and writing to Sandbox.

## Sandbox app configuration

Offer these options only for a gitignored, untracked file such as `.env.local` or `.env` that matches the server's configuration. Never overwrite existing values silently or use Production keys or browser-exposed prefixes (`NEXT_PUBLIC_`, `VITE_`, `PUBLIC_`, `REACT_APP_`).

- The developer can set `STRADDLE_API_KEY` and `STRADDLE_ENVIRONMENT=sandbox` directly in that file, outside the agent.
- Host-side `straddle auth write-env` requires a saved CLI Sandbox key. If none is saved, offer `straddle auth login` with explicit approval first. Once the key is saved, get separate approval for `straddle auth write-env`. Name only commands the installed CLI supports.

## Missing configuration is an error

Before a Straddle operation, check the credential and environment for the route it uses. Do not ask about `straddle-api` OAuth when the CLI or SDK covers the step, and do not require a local key when an OAuth-connected agent only completes a supported account read. For a step that uses the hosted API MCP, confirm OAuth sign-in, Wizard-managed `straddle mcp stdio`, or header auth in the client, not a key in the shell. Neither a saved CLI key nor a list of MCP tools proves the MCP connection works for the selected account. In an existing session (`session=existing-session`), check only the access the current task needs and never assume inherited environment variables, `PATH`, or managed MCP. If no permitted route exists for a required capability, name the missing capability, explain how to restore it, and retry that step; distinguish missing connection or capability from denied access (`403`, permissions, declined approval), mismatched account, and unsafe environment, and never route around a denial or relax an approval. Never return an empty result or report success instead.

For CLI requests, establish destination, credentials, and account scope offline first. `straddle auth status --agent` reports presence and source without printing the key. Use the [offline scope fields](wizard-program.md#match-the-offline-scope) to omit the config path. `straddle doctor` sends `GET /` before reporting and can exit 0 with no key. It proves reachability only. Verify authentication with an approved live read on the selected host. Don't use `doctor --verify-auth` for a single environment: a `401` triggers another request with the key to the other environment.
