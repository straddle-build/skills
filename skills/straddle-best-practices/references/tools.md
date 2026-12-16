# Tools

Each tool has one job. Use the one that fits and do not substitute another.

## Docs MCP (`straddle-docs`)

`https://mcp.straddle.com/docs`, no credential. Use it to search Straddle guides and the API reference via `search-documentation` (`question`). It is meant to be search-only. If its tool list includes `straddle_api_read`, `straddle_api_write`, `straddle_get_account_context`, `search`, `execute`, or other API tools, do not call them: report that the Docs MCP is exposing execution and use the API MCP rules below instead.

The same content is published as [llms.txt](https://straddle-build-straddle-openapi.apidocumentation.com/llms.txt) for direct reading.

## API MCP (`straddle-api`)

`https://mcp.straddle.com/mcp`, authenticated with Clerk OAuth (Sandbox or Production selected on the consent page) or Direct Bearer (`Authorization: Bearer <key>`, defaulting to Sandbox; `X-Straddle-Environment: production` selects Production). No Scalar login.

The plugin registers `straddle-api` with keyless OAuth (no `Authorization` header, no `bearer_token_env_var`, and no Cursor API-key variable). When the client connects, it runs the RFC 9728 OAuth flow and signs in through Clerk, where the developer selects Sandbox or Production and binds a key. No `STRADDLE_API_KEY` is needed in the shell for OAuth-connected API MCP calls (SDKs and the CLI still read `STRADDLE_API_KEY`). Headless or header-auth clients can still pass Direct Bearer (`Authorization: Bearer <key>`, with optional `X-Straddle-Environment: production`) per the published [connect-mcp guide](https://straddle-build-straddle-openapi.apidocumentation.com/connect-mcp). Registration alone never proves authenticated access: a server that has not completed OAuth sign-in or whose bearer credential is unset is not authenticated.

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
- `straddle auth status --agent` and `straddle agent-context` run offline. The first reports whether a key is configured (environment or saved CLI credentials), never its value. The second reports `runtime_context` with the resolved environment, integration type, and acting account (CLI v1.0.3 and later; absent in v1.0.2). The resolved environment defaults to Sandbox, so it is not proof of an explicit selection.
- `straddle doctor --agent` sends `GET /` to the resolved host before it reports, so it is a network check, not a preflight. Its `credentials: present, not verified` does not verify the key.
- `straddle which "<capability>" --agent` finds the command for a task. `straddle sandbox` prints deterministic `sandbox_outcome` values and test bank data. A command that exists in the CLI is not proof that its operation is in the public contract; check the contract before using it.
- Do not run `straddle sync`, `sql`, or other local-store commands for integration work.
