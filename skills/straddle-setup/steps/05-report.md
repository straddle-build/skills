# Step 5: Report

- **Needs:** summaries from steps 2 to 4.
- **Tools:** Write for `straddle-setup.md` at the repository root only.
- **Next:** hand off to [straddle-plan](../../straddle-plan/SKILL.md) when the status is not `blocked`. When it is `blocked`, the run ends at the handoff and waits for the developer. In a [Straddle Wizard program](../../straddle-best-practices/references/wizard-program.md) session, a status other than `blocked` ends Setup, not the turn: give this step's reply and print its handoff line first, then start the next listed skill in this same reply, as that page says. The Wizard ticks a step only on its handoff. This step's Tools line doesn't limit that.

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-setup","step":"05-report"}
```

## Classify

Classify every row. A check that did not run is never `passed`.

The status is `blocked` when any of these holds:

- no local API key for SDK or CLI use. This blocks overall readiness, not an OAuth API MCP connection. When step 4 verified OAuth, report API MCP as configured and name its bound environment. A saved CLI Sandbox login satisfies CLI credentials; when Wizard readiness also reports `app_env=written` or `app_env=already-set`, local app/SDK configuration is satisfied too without exporting `STRADDLE_API_KEY` in the shell.
- an environment that was not explicitly selected (a resolved default without developer or Wizard confirmation is a configuration failure)
- an environment other than Sandbox, an invalid saved context, or a reachability check that ran and failed
- conflicting hosts, conflicting environments, conflicting accounts, a Production key in a Sandbox run, or a revoked key (`401`)
- the Straddle CLI is missing
- the Docs MCP is not registered or its search failed
- the API MCP is not registered or its discovery failed
- an authenticated check ran and failed
- the plugin version disagrees with the running client's native manifest version (when this client has one)
- the agent client is not Claude Code, Codex, Cursor, OpenCode, or OMP
- the integration type or SDK is unknown and the developer has not answered

The status is `ready_with_warnings` when nothing blocks but something is incomplete: a reachability or authenticated check `not run`, `api_mcp=managed-stdio-configured` with no authenticated read yet, `app_env=skipped` when only a saved CLI login exists and the app server still needs local env config, a CLI older than v1.0.3 (no `runtime_context` and no `--idempotency-key` on creates), no acting account on a platform, fewer than two Sandbox accounts for a platform, the chosen SDK not installed yet, a plugin or skill version that could not be read, or a Docs MCP that exposes execution tools. Otherwise it is `ready`.

## Report

Write the report to `straddle-setup.md` at the repository root, replacing an earlier one, and give the same report in your reply. Open with two or three plain sentences in the [Straddle voice](../../straddle-best-practices/references/voice.md): whether the project is ready, every blocking check when it's `blocked` (otherwise the one thing that matters most), and what happens next.

When step 3 found a blocking configuration failure, print its bold line word for word after those sentences, before any table. For example: **Blocking configuration failure: no API key (`STRADDLE_API_KEY` is not set).** Name what the developer sets and where. Then account for the requests that actually ran:

- If none ran (by Wizard or Setup), print "No Straddle API request was sent."
- If only `straddle_get_account_context` ran and it verified OAuth, print "No SDK or CLI request was sent. One read-only API MCP call verified the OAuth connection."
- If checks were reused from a matching `Straddle Wizard readiness:` handoff in this `session=wizard-managed` run, distinguish what Wizard verified in this run from what Setup executed in this run (for example: "Wizard verified CLI reachability, CLI auth, and managed API MCP in this run; Setup ran offline scope checks only and sent no additional Straddle API request.").
- Otherwise name the requests and their results, including any failed verification. Never report a failed or skipped call as a verified connection or as zero requests.

When the client doesn't allow the write, give the report in the reply and say `straddle-setup.md` wasn't written.

The header block comes first, because the Straddle Wizard reads it. `Status` is `complete` when the classification above is `ready` or `ready_with_warnings`, and `blocked (<each blocking check>)` when it is `blocked`. The `API key present` line says `yes` or `no` and never holds a value.

```markdown
# Straddle Setup report

Status: complete | blocked (<each blocking check, comma-separated>)
Environment: <base URL>, explicitly selected (env var / developer-confirmed / Wizard-confirmed) | <base URL>, resolved default only | unknown
Integration type: account | saas | marketplace | unknown
API key present: yes (env var / saved CLI credentials), not verified | yes (env var / saved CLI credentials), verified | no
SDK: <package> <version> | not installed, add <package> <version> | unknown
Acting account: <id> | none | not required
Setup result: ready | ready_with_warnings | blocked

| Check | Result | Evidence |
| --- | --- | --- |
| Agent client | Claude Code / Codex / Cursor / OpenCode / OMP / unsupported | session |
| Agent Plugin | <version> / unknown | plugin root `plugin.json` |
| Native client manifest | <version> / none for this client | `.claude-plugin/`, `.codex-plugin/`, or `.cursor-plugin/` `plugin.json` |
| Skills | straddle-setup <version>, straddle-plan <version>, straddle-best-practices <version> | skill `metadata.version` |
| Straddle Wizard | not installed / <version> | |
| Straddle CLI | <version> / missing; idempotent creates yes (v1.0.3 or later) / no | `straddle --version` |
| API key | present (env var / saved CLI credentials), verified / not verified / missing | `straddle auth status` |
| Local app env | written / already-set / skipped / not-needed / unknown | Wizard readiness (`app_env`) or shell |
| Environment | <base URL>, explicitly selected (env var / developer-confirmed / Wizard-confirmed) / resolved default only | `agent-context`, `printenv STRADDLE_ENVIRONMENT`, `printenv STRADDLE_BASE_URL`, Wizard or developer |
| API reachability (CLI) | passed (Wizard / Setup) / failed / not run (<reason>) | `straddle doctor` or Wizard readiness |
| Authenticated request (CLI) | passed (Wizard / Setup) / failed (<status>) / not run (<reason>) | `straddle accounts list`, `doctor --verify-auth`, or Wizard readiness |
| Integration type | account / saas / marketplace / unknown | runtime_context or developer |
| Acting account | <id> / none / not required | runtime_context |
| Sandbox accounts for A/B | <count> / unknown | |
| Docs MCP | search passed / warning: exposes execution tools / not registered / search failed | |
| API MCP discovery | passed / not registered / failed | search |
| API MCP authenticated | passed (Wizard / Setup; OAuth / managed stdio, `<env>`) / passed / failed (<status>) / not run (<reason>) | `straddle_get_account_context`, `straddle_api_read`, or Wizard readiness |
| SDK | <package> <version> / not installed, add <version> / choose one | lockfile |

## Blocking
## Warnings
## Unknown, needs the developer
## Next actions
```

Next actions are exact, non-destructive steps the developer can choose, such as `export STRADDLE_API_KEY` in their own shell (for SDK and CLI runs), saving a Sandbox key via `straddle auth login` or `straddle auth set-token` (separate approval), writing a gitignored project env file via host-side `straddle auth write-env` (separate approval, when a saved CLI Sandbox key exists and the app needs local env vars), or following the connect-mcp guide. Never tell an OAuth-connected or Wizard-managed (`straddle mcp stdio`) developer to set or paste an API key for MCP, and never ask a Wizard-managed developer for OAuth login, another key, or a shell export when saved CLI Sandbox login, managed stdio MCP, and local app env are already configured. If `STRADDLE_API_KEY` is missing in a standalone OAuth run, scope that step to SDK and CLI commands only. In `session=existing-session`, when the existing client cannot safely use managed MCP, offer a supported CLI action or starting a new Wizard-managed session when applicable, and never ask for a key in chat. On a conflict or revoked key (`401`), keep any draft or plan and name only the affected step to retry after correction. When the status is `blocked`, name what the developer sets and where, then end with running Setup again: no network check or Straddle request is offered, not even for after the fix. For a platform, the next Integrate action is creating or reusing the two Sandbox accounts after its preview and approval. Setup does not do it.

If the developer asked for Straddle operations rather than a readiness check, Setup runs none of them. List each requested operation under Next actions as work for [straddle-integrate](../../straddle-integrate/SKILL.md) once the blockers are fixed, and word the reply as [straddle-best-practices](../../straddle-best-practices/SKILL.md#when-a-rule-blocks-the-task) requires when a rule blocks the task.

End with:

```markdown
## Verify before merging

- [ ] No API key, token, or `.env` content appears in this report or the conversation.
- [ ] Authenticated checks marked passed were actually executed in this run (by Wizard with matching scope, or by Setup).
- [ ] The environment is Sandbox.
- [ ] Setup created or changed nothing except `straddle-setup.md`.
```

Then print the handoff on one line, followed by one or two short sentences with the result and next step. For example: "Setup's done. Planning the integration with you is next." For a missing local key: "Set `STRADDLE_API_KEY` in the shell where you run the SDK or CLI, then run Setup again."

```text
STRADDLE_HANDOFF {"skill":"straddle-setup","status":"<status>","report":"<one-paragraph summary of the table and blockers>"}
```

Outside a Wizard program, the handoff ends Setup's turn. In either case, don't continue into the developer's original request after it, whether with more tool calls or by asking for values that would let the request run as asked. In a [Straddle Wizard program](../../straddle-best-practices/references/wizard-program.md) session, a status other than `blocked` ends Setup, not the turn: start the next listed skill as that page says.
