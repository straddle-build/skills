# Step 2: Configuration

- **Needs:** step 1 summary.
- **Tools:** Read, Grep. Bash only for `command -v straddle`, `straddle --version`, `straddle auth status --json` with the [offline field selection](../../straddle-best-practices/references/wizard-program.md#match-the-offline-scope), `straddle agent-context`, `printenv STRADDLE_ENVIRONMENT`, and `printenv STRADDLE_BASE_URL`. No `straddle doctor` or MCP call.
- **Next:** [03-code.md](03-code.md), or [06-report.md](06-report.md) with status `blocked`.

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-go-live","step":"02-configuration"}
```

Establish two facts offline, before any command or tool that can reach Straddle:

1. **Credential present.** Check `authenticated` and `source` in the filtered `straddle auth status --json` result. `verified: false` means no request ran. In a matching `session=wizard-managed` run, `Straddle Wizard readiness:` can confirm a saved CLI `sandbox` login, managed `straddle mcp stdio` (`managed-stdio-verified` or `managed-stdio-configured`), or approved `straddle auth write-env` (`app_env=written` or `already-set`) for the corresponding route only. Explicit Production read sessions require `straddle mcp stdio --env production`, read ONLY the `production` slot (no sandbox fallback), and send `X-Straddle-Environment: production` (masked read-only; `straddle_api_write` omitted and rejected server-side). Neither a saved CLI key nor a list of MCP tools proves the MCP connection works for the selected account. Don't request OAuth, another key, or a shell export for a configured route, and continue without API MCP when the CLI or SDK covers what Go Live needs (only ask about `straddle-api` OAuth when the step actually uses API MCP). An OAuth-connected agent can complete a supported account read without a local `STRADDLE_API_KEY`; if the next step runs the developer's app, offer to configure the project's gitignored Sandbox env file then with separate approval, and never report OAuth as SDK access or ask the developer to authenticate MCP again. Don't use Sandbox credentials as proof of production configuration. If the CLI is absent or can't see a deployment credential, ask the developer about presence only. Record `unknown` if they can't say. Never read `.env*` or CLI config files.
2. **Environment explicit.** The developer states Sandbox or production, or a matching `Straddle Wizard readiness:` handoff (`session=wizard-managed`) confirms it. Check `STRADDLE_ENVIRONMENT` and `STRADDLE_BASE_URL` for conflicts. Compare `runtime_context.environment` from `straddle agent-context` with the stated host and check the [offline scope](../../straddle-best-practices/references/wizard-program.md#match-the-offline-scope). The default Sandbox URL doesn't confirm a choice. Without `runtime_context` (CLI v1.0.2 and earlier), use only the developer's statement. Without either confirmation the environment is unknown.
3. **Existing sessions and conflicts.** In `session=existing-session`, never assume inherited environment variables, `PATH`, or managed MCP, and check only the access Go Live needs. Stop before any Straddle request on denied access (`403`, permissions, or declined approval; never route around a denial or relax an approval), conflicting hosts, conflicting environments, conflicting accounts, a Production key in a Sandbox run, or an authentication failure (`401`), keeping the plan and report draft intact and retrying only the affected step after correction.

When the credential is missing or unknown, or the environment is unknown, print this line and skip every later check that could reach Straddle, including `straddle doctor`:

```text
Configuration error: <no Straddle credential is configured | credential presence is unknown | environment is not set explicitly>. No Straddle request was sent.
```

When a credential is missing, the developer can set `STRADDLE_API_KEY` in their own shell or deployment secrets. For a local Sandbox server, offer [Sandbox app configuration](../../straddle-best-practices/references/environments-and-credentials.md#sandbox-app-configuration). If no Sandbox key is saved, offer `straddle auth login` or `straddle auth set-token` with approval first. Only with a saved Sandbox key and separate approval can `straddle auth write-env` configure a gitignored, untracked file the server loads. It refuses Production keys and browser-exposed prefixes `NEXT_PUBLIC_`, `VITE_`, `PUBLIC_`, `REACT_APP_`. Name only subcommands that appear in the installed CLI's `straddle auth --help`, and never ask for the key in chat.

Only when both facts are established with no conflict may a later step use `straddle doctor --agent` for reachability (not authenticated verification); it sends a request to the resolved host. Code and dashboard checks in steps 3 and 5 still run without these facts, because they read files and ask the developer. The final status is `blocked` if the environment or credential cannot be established or conflicts.

**Summary for step 3:** credential present, missing, or unknown and its source, environment and its source, resolved CLI host, CLI version.
