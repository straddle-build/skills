# Tools

Each tool has one job. Use the one that fits and do not substitute another.

## Docs MCP (`straddle-docs`)

`https://mcp.straddle.com/docs`, no credential. Use it to search Straddle guides and the API reference via `search-documentation` (`question`). It is meant to be search-only. If its tool list includes `straddle_api_read`, `straddle_api_write`, `straddle_get_account_context`, `search`, `execute`, or other API tools, do not call them: report that the Docs MCP is exposing execution and use the API MCP rules below instead.

The same content is published as [llms.txt](https://straddle-build-straddle-openapi.apidocumentation.com/llms.txt) for direct reading. Docs MCP stays public and needs no credential. When Docs MCP is absent or its search fails and published docs, `llms.txt`, or the installed SDK source covers what the step needs, continue without blocking, record the missing optional connection in details, and never ask the developer to sign in to Docs MCP.

## API MCP (`straddle-api`)

`https://mcp.straddle.com/mcp`, authenticated with Clerk OAuth (Sandbox or Production selected on the consent page) or Direct Bearer (`Authorization: Bearer <key>`, defaulting to Sandbox; `X-Straddle-Environment: production` selects Production). No Scalar login.

The plugin registers `straddle-api` with keyless OAuth (no `Authorization` header, no `bearer_token_env_var`, and no Cursor API-key variable). Standalone plugins default to OAuth, and desktop and web apps use OAuth for API MCP. When a standalone client connects via OAuth, it runs the RFC 9728 OAuth flow and signs in through Clerk, where the developer selects Sandbox or Production and binds a key. No `STRADDLE_API_KEY` is needed in the shell for OAuth-connected API MCP calls (SDKs and the CLI still use their own credential route). In standalone terminal clients, honor explicitly configured Direct Bearer auth (`Authorization: Bearer <key>`, with optional `X-Straddle-Environment: production`) per the published [connect-mcp guide](https://straddle-build-straddle-openapi.apidocumentation.com/connect-mcp). Never overwrite an existing client connection or copy a saved CLI key into another session. Registration alone never proves authenticated access: a server that has not completed OAuth sign-in or whose bearer credential is unset is not authenticated, and neither a saved CLI key nor a list of MCP tools proves the MCP connection works for the selected account.

An OAuth-connected agent can complete a supported account read without a local `STRADDLE_API_KEY`. If the next step runs the developer's app, offer to configure the project's gitignored Sandbox env file then with separate approval. Never report OAuth as SDK access, and never ask an OAuth-connected developer to authenticate API MCP again.

When the Straddle CLI or SDK covers what a step needs, continue even if `straddle-api` is missing or unavailable. Record the missing optional MCP connection in details rather than blocking, and ask about `straddle-api` OAuth only when the step actually uses API MCP.

In a [Wizard-managed session](wizard-program.md#readiness-handoff) (`session=wizard-managed`), Wizard can launch `straddle mcp stdio` for `claude`, `codex`, `opencode`, and `omp`. For Sandbox, it reads the saved CLI `sandbox` slot in-process and forwards Direct Bearer to `https://mcp.straddle.com/mcp` with zero open TCP ports and no key in the prompt, logs, or agent environment; never ask about OAuth sign-in. Explicit Production read sessions require `straddle mcp stdio --env production`, read ONLY the `production` slot (no sandbox fallback), and send `X-Straddle-Environment: production` (masked read-only; `straddle_api_write` is omitted and rejected server-side). Use only the server Wizard isolated for this session. OMP calls it `straddle-api-managed`. This is the same hosted API MCP, not an additional service.

With matching offline scope, reuse `api_mcp=managed-stdio-verified`. For `api_mcp=managed-stdio-configured`, verify with one approved read only when the task needs API MCP; neither a saved CLI key nor a list of MCP tools proves the MCP connection works for the selected account. Neither managed mode needs OAuth sign-in, another key, or a shell export. Cursor can't isolate a per-session MCP server from existing settings. On Cursor or in `session=existing-session`, don't assume managed MCP. Use standalone OAuth, a supported CLI action, or a new Wizard session on a client that supports isolation.

In Sandbox it exposes five tools (`search`, `search-documentation`, `straddle_get_account_context`, `straddle_api_read`, `straddle_api_write`). In Production it exposes four tools (`search`, `search-documentation`, `straddle_get_account_context`, `straddle_api_read`); `straddle_api_write` is omitted from `tools/list` and rejected server-side because Production MCP is masked operational read-only. It also provides built-in prompts: `diagnose-setup`, `inspect-payment-lifecycle`, `check-account-scoping`, `debug-webhook-verification`, and Sandbox-only `prototype-sandbox-payment`.

- `search` reads the OpenAPI specification (`question`, `operations`, or `refs`) and sends no Straddle API request (no API key is sent to Scalar).
- `search-documentation` searches Straddle guides and the API reference (`question`).
- `straddle_get_account_context` inspects the connected environment (`sandbox` or `production`), read/write policy, operation counts, and accessible accounts.
- `straddle_api_read` executes allowlisted masked `GET` operations in both Sandbox and Production. All seven unmask and reveal operations are blocked server-side in both environments and stay SDK/CLI-only.
- `straddle_api_write` executes allowlisted Sandbox write operations (`POST`, `PUT`, `PATCH`) for interactive Sandbox prototyping only after the preview and approval in [writes-and-approval.md](writes-and-approval.md). It is omitted and rejected server-side in Production, and never runs the fourteen excluded operations (including any `DELETE`) listed in [writes-and-approval.md](writes-and-approval.md), whatever the approval.
- Individual skills can be stricter. Setup and Plan make no remote writes, so they use only the reads their steps name.
- Keep the client's tool approval prompts on.

## SDKs

Application code uses the released Scalar SDK for the developer's language (versions in [SKILL.md](../SKILL.md)). Read the installed package in the current project's dependency tree, including its `api.md`, README, and any generated agent skill, before naming a method, option, or type. Only inspect an SDK declared and installed for this project; never search outside the current repository for another copy, and do not rely on memory or on docs for a different version.

## Straddle CLI

Use the CLI for diagnostics, sandbox reference data, and approved sandbox writes.

- Add `--agent` to every command for JSON and non-interactive output.
- Add `--data-source live` to every read. Integration verification needs the API's current state, and a local snapshot can be stale.
- Run writes with `--dry-run` first. See [writes-and-approval.md](writes-and-approval.md).
- `straddle auth status --agent` and `straddle agent-context` run offline. Select only the [offline scope fields](wizard-program.md#match-the-offline-scope) for status. `runtime_context` reports the resolved environment, integration type, and acting account (CLI v1.0.3 and later; absent in v1.0.2). The default Sandbox URL isn't an explicit selection.
- `straddle doctor --agent --select api` sends `GET /` to the resolved host. It proves reachability, not authentication. After confirming scope offline, use one approved live, uncached read on that host: `straddle accounts list` for a platform or `straddle customers list` for a direct account. Don't use `doctor --verify-auth` for a Sandbox-only check. A Sandbox `401` makes it try the key against Production.
- Host-side auth commands require separate explicit developer approval and should be named only when listed in the installed CLI's `--help`: `straddle auth login` or `straddle auth set-token` to save or replace a CLI key, `straddle auth write-env` to write `STRADDLE_API_KEY` and `STRADDLE_ENVIRONMENT=sandbox` to a gitignored, untracked project env file (refusing Production keys and browser-exposed prefixes `NEXT_PUBLIC_`, `VITE_`, `PUBLIC_`, `REACT_APP_`, never silently overwriting), and `straddle mcp stdio` (defaulting to the saved `sandbox` slot; explicit Production read sessions require `--env production`, reading ONLY the `production` slot with no sandbox fallback and sending `X-Straddle-Environment: production`, masked read-only) for Wizard-launched per-session stdio MCP forwarding.
- `straddle which "<capability>" --agent` finds the command for a task. `straddle sandbox` prints deterministic `sandbox_outcome` values and test bank data. A command that exists in the CLI is not proof that its operation is in the public contract; check the contract before using it.
- Do not run `straddle sync`, `sql`, or other local-store commands for integration work.
