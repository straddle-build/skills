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

- no local API key for SDK or CLI use. This blocks overall readiness, not an OAuth API MCP connection. When step 4 verified OAuth, report API MCP as configured and name its bound environment. A saved CLI Sandbox login satisfies CLI credentials. Count `app_env=written` or `app_env=already-set` for the app only when the Wizard scope still matches. Report invalidated app configuration as `unknown`, never as configured.
- an environment that was not explicitly selected (`unsafe environment (environment not explicitly selected)`: a resolved default without developer or Wizard confirmation is a configuration failure)
- an environment other than Sandbox (`unsafe environment (environment other than Sandbox)`), an invalid saved context, or a reachability check that ran and failed
- conflicting hosts, conflicting environments (`unsafe environment (<detail>)`), conflicting accounts or mismatched account scope (`conflicting accounts (<detail>)` or `account mismatch (<detail>)`), a Production key in a Sandbox run (`unsafe environment (Production key in a Sandbox run)`), or an authentication failure (`invalid or revoked key (401)` for key auth, `authentication failed (401)` for OAuth). A `401` alone doesn't prove revocation.
- denied access (`denied access (403)`, `denied access (permissions)`, or `denied access (declined approval)`), including during Docs search or API discovery. Never route around a denial or relax an approval. Declining Setup's optional unrequested verification read remains `not run (declined)` under `ready_with_warnings`.
- no permitted route for a required capability (`no permitted route (<missing capability>)`), for example neither the Straddle CLI nor API MCP is available for a required check, or Docs MCP is missing with no published docs (`llms.txt`) or installed SDK fallback. Name the missing capability, explain how to restore it, and retry that step.
- the Straddle CLI is missing
- an authenticated check on a required route ran and failed. A `401`, `403`, or scope or environment conflict blocks on any route. If an optional API MCP read failed only because the service was unavailable and the CLI or SDK covers the step, report the failed read and warn instead.
- the plugin version disagrees with the running client's native manifest version (when this client has one)
- the agent client is not Claude Code, Codex, Cursor, OpenCode, or OMP
- the integration type or SDK is unknown and the developer has not answered

Missing or unavailable `Docs MCP` (when published docs/`llms.txt` or the installed SDK covers documentation) and missing or unavailable `API MCP` (when the CLI or SDK covers the step) are **not** blocking. Record them under `## Warnings` (`Setup result: ready_with_warnings`, `Status: complete`), and never tell the developer to sign in to a service the task won't use.

The status is `ready_with_warnings` when nothing blocks but something is incomplete: missing or unavailable optional `Docs MCP` (`not registered (optional)`, `unavailable (optional)`, or `search failed (optional)`), missing or unavailable optional `API MCP` (`not registered (optional)`, `unavailable (optional)`, or `failed (optional)`), a reachability or authenticated check `not run` (including `not run (declined)` for an optional read), `api_mcp=managed-stdio-configured` with no authenticated read yet, `app_env=skipped` or unknown when the app still needs local configuration, a CLI older than v1.0.3 (no `runtime_context` and no `--idempotency-key` on creates), no acting account on a platform, fewer than two Sandbox accounts for a platform, the chosen SDK not installed yet, a plugin or skill version that could not be read, or a Docs MCP that exposes execution tools. Otherwise it is `ready`.

## Report

Write the report to `straddle-setup.md` at the repository root, replacing an earlier one, and give the same report in your reply. Open with two or three plain sentences in the [Straddle voice](../../straddle-best-practices/references/voice.md): whether the project is ready, every blocking check when it's `blocked` (otherwise the one thing that matters most), and what happens next.

When step 3 found a blocking configuration failure, print its bold line word for word after those sentences, before any table. For example: **Blocking configuration failure: no API key (`STRADDLE_API_KEY` is not set).** Name what the developer sets and where. Then account for the requests that actually ran:

- If none ran (by Wizard or Setup), print "No Straddle API request was sent."
- If only `straddle_get_account_context` ran and it verified OAuth, print "No SDK or CLI request was sent. One read-only API MCP call verified the OAuth connection."
- If Wizard ran checks in this run, distinguish the checks reused for matching scope, any invalidated results, and the requests Setup made, including failures. For example: "Wizard verified CLI reachability, CLI auth, and managed API MCP in this run. Setup checked scope offline and sent no additional Straddle API request."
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
| Authenticated request (CLI) | passed (Wizard / Setup) / failed (<status>) / not run (<reason>) | `straddle accounts list`, `straddle customers list`, or Wizard readiness |
| Integration type | account / saas / marketplace / unknown | runtime_context or developer |
| Acting account | <id> / none / not required | runtime_context |
| Sandbox accounts for A/B | <count> / unknown | |
| Docs MCP | search passed / warning: exposes execution tools / not registered (optional) / unavailable (optional) / search failed (optional) / failed (<reason>) / not run (<reason>) | |
| API MCP discovery | passed / not registered (optional) / unavailable (optional) / failed (optional) / failed (<reason>) / not run (<reason>) | search |
| API MCP authenticated | passed (Wizard / Setup; OAuth / managed stdio, `<env>`) / passed / failed (403, denied access) / failed (<status>) / not run (optional, API MCP unavailable) / not run (optional, not needed for this step) / not run (<reason>) | `straddle_get_account_context`, `straddle_api_read`, or Wizard readiness |
| SDK | <package> <version> / not installed, add <version> / choose one | lockfile |

## Blocking
## Warnings
## Unknown, needs the developer
## Next actions
```

Give exact, non-destructive next actions. The developer can set `STRADDLE_API_KEY` in their own shell for the SDK or CLI. Name only commands the installed CLI supports. Never ask for a key in chat, credentials already configured, or a key for OAuth or managed API MCP.

An OAuth-connected agent can complete a supported account read without a local key. Never report OAuth as SDK access or ask the developer to authenticate MCP again. Only when the next step runs the developer's app and its server needs credentials, offer these options:

- The developer sets `STRADDLE_API_KEY` and `STRADDLE_ENVIRONMENT=sandbox` directly in a gitignored, untracked project env file the server loads.
- If the CLI has no saved Sandbox key, offer to save one with `straddle auth login` or `straddle auth set-token` with explicit approval. Only with a saved Sandbox key, offer host-side `straddle auth write-env` for that same file with separate approval. Setup itself never runs these commands.

Never overwrite an existing client connection or copy a saved CLI key into another session. For missing managed stdio, follow step 4's Wizard recovery, not standalone sign-in. In `session=existing-session`, offer a supported CLI action or a new Wizard-managed session if the client can't use managed MCP.

When `blocked`, name what to fix and where. Distinguish **missing capability / no permitted route**, **denied access** (`403`, permissions, or declined approval; never route around a denial or relax an approval), **mismatched account**, and **unsafe environment**. On a conflict, denied access, missing capability, or authentication failure (`401`), keep the draft or plan and end with retrying only the affected step after correction. For other blockers, end with running Setup again. Don't offer a network check or Straddle request, even for after the fix. For a platform, creating or reusing two Sandbox accounts belongs to Integrate after its preview and approval, never to Setup.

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
