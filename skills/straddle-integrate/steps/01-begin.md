# Step 1: Begin

- **Needs:** the developer's request and `straddle-integration-plan.md` at the repository root.
- **Tools:** Read, Glob, Grep; Bash only for the offline checks below, the plan approval hash, `straddle --version`, `straddle auth status --agent` with the offline field selection, and `straddle agent-context`. Edit only for the two approval lines in the plan's Status section and, when recording that approval, an existing `straddle-plan-visual.html`, as [Recorded approval](#recorded-approval) says. No other writes, and no command that can reach Straddle, including `straddle doctor`.
- **Next:** [02-sources.md](02-sources.md).

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-integrate","step":"01-begin"}
```

Read [straddle-best-practices](../../straddle-best-practices/SKILL.md).

## The approved plan

Read `straddle-integration-plan.md`. Integrate needs, from the plan:

- an approval: a [recorded approval](#recorded-approval) that matches the current file, or the developer approving the current plan in this conversation. In a session the Straddle Wizard reopened, only the recorded approval counts, or one the developer gives after the reopen message, as [Reopened sessions](../../straddle-best-practices/references/wizard-program.md#reopened-sessions) says.
- integration type, SDK, and notification path decided, not `Unresolved`
- the file-change table, which becomes the only files Integrate may change
- the future Sandbox writes table

If there is no plan, or it is not approved, print `STRADDLE_ABORT` with the reason, skip steps 2 to 6, and go straight to [step 7](07-handoff.md). It writes the `blocked` report, with plan hash `none (plan not approved)`, and prints the `blocked` handoff that sends the developer to [straddle-plan](../../straddle-plan/SKILL.md). Change no file and send no Straddle request on the way. Do not reconstruct a plan from the request. A request that adds files or writes beyond the plan needs the plan updated and approved first. Say which items are new.

### Recorded approval

A later step may run in a new session, so an approval lasts only when it is written into the plan. The Status section records it in two lines:

```markdown
- Plan state: Approved
- Approval: <YYYY-MM-DD>, "<the developer's words>", recorded by <straddle-plan | straddle-integrate | straddle-test>, sha256 <64 hex characters>
```

The hash covers the plan file without those two lines, so recording them doesn't change it. Compute it with:

```bash
grep -v -e '^- Plan state:' -e '^- Approval:' straddle-integration-plan.md | { sha256sum 2>/dev/null || shasum -a 256; } | cut -c1-64
```

- **Accept** a recorded approval, including one from an earlier session, only when the state is `Approved` and the command prints the recorded hash.
- **Reject** `Approved` with no `Approval` line or with a different hash. The plan changed after approval, or the approval was never recorded. Say so, and treat the plan as unapproved until the developer approves the current file.
- **Record** an approval when the plan has no valid one and the developer approves the current plan in this conversation, in their own words. In a reopened Wizard session, that approval must come after the reopen message. Before step 2, set `Plan state: Approved`, run the command, and write the `Approval` line with today's date, their words, `recorded by straddle-integrate`, and the hash. Change nothing else in the plan.
- **Refresh an existing view** when you record an approval. Integrate never creates a visual file. If `straddle-plan-visual.html` already exists at the repository root when Integrate records an approval of `straddle-integration-plan.md`, update the view in place with Edit before step 2. It must match the approved Markdown plan and show **Approved** with no draft label, as [HTML structure](../../straddle-best-practices/references/show-me.md#html-structure) and [straddle-design.md](../../straddle-best-practices/references/straddle-design.md) say. If the update fails, report the failure, print `STRADDLE_ABORT` with that reason, and go to [step 7](07-handoff.md). Never continue with a Draft view beside an Approved plan.
- **Refuse to accept or record** on a plan whose state is `Blocked`, or that has an `Unresolved` item affecting a file it lists or a write it plans. This holds even when the developer says yes, and even when a recorded approval's hash matches, because an approval never clears a blocker. Name the items, treat the plan as not approved, and hand off to the skill that wrote the plan to resolve them.
- **Refuse to accept or record** on a plan with `Plan origin: adopted` while any `Decisions` row still has source `inferred from <file:line>` or `assumption`. This holds even when a recorded approval's hash matches, because Plan treats that plan as unapproved until the developer confirms those rows. Name the rows, treat the plan as not approved, and hand off to [straddle-plan](../../straddle-plan/SKILL.md).

Keep the hash the command printed as this run's plan hash. Step 7 writes it into `straddle-integration-report.md`, and Test and the Straddle Wizard use it to tell which plan a report belongs to. When no approval was accepted or recorded, the plan hash is `none (plan not approved)`.

## Configuration, offline first

Establish the environment and credential presence before running any command that can reach Straddle. `straddle doctor` does not qualify, because it sends `GET /` before it checks auth, so do not use it as a preflight. Never print, echo, or read a credential value, and never open `.env*` files or the CLI's config file.

```bash
printf 'STRADDLE_ENVIRONMENT=%s\n' "${STRADDLE_ENVIRONMENT:-<unset>}"
printf 'STRADDLE_BASE_URL=%s\n' "${STRADDLE_BASE_URL:-<unset>}"
if [ -n "${STRADDLE_API_KEY:-}" ]; then key=present; else key=missing; fi
echo "STRADDLE_API_KEY $key"
```

For a Wizard handoff, run `straddle agent-context` and `straddle auth status --agent` with the [offline scope fields](../../straddle-best-practices/references/wizard-program.md#match-the-offline-scope). Check the resolved host, credential source, and workspace or acting account before counting any Wizard result. A direct account has `acting_account: null`. Use `workspace.account_id` instead.

**Environment.** Only an explicit selection counts: `STRADDLE_ENVIRONMENT=sandbox`, `STRADDLE_BASE_URL=https://sandbox.straddle.com`, or a matching `Straddle Wizard readiness:` handoff (`session=wizard-managed`, `environment=sandbox`, `destination=https://sandbox.straddle.com`) whose offline CLI `runtime_context.environment` is `https://sandbox.straddle.com` with no conflicting shell variables (see [Readiness handoff](../../straddle-best-practices/references/wizard-program.md#readiness-handoff)). A default is not a selection. That includes the SDK's default base URL and the CLI's `runtime_context.environment`, which reports what the CLI resolved, not what the developer chose. The one other accepted target is an explicitly declared offline synthetic localhost upstream, under every condition in [offline-synthetic-target.md](../references/offline-synthetic-target.md). Any other value, including Production, an undeclared localhost URL, or any other host, is a configuration error for Integrate.

**Conflicts and failures.** Stop before sending any Straddle request on denied access (`403`, permissions, or declined approval; never route around a denial or relax an approval), conflicting hosts, conflicting environments (`STRADDLE_ENVIRONMENT` vs. `STRADDLE_BASE_URL`, or shell vs. CLI), conflicting accounts (**mismatched account**), a Production key (`sk_live_`) in a Sandbox run (**unsafe environment**), or a revoked key (`401`). When no permitted route exists for a required capability, name the missing capability, explain how to restore it, and retry that step. Keep the approved plan and draft work intact.

**Credential presence, per route.** Each check reports presence only and never proves the key works (unless a matching `session=wizard-managed` handoff already recorded verified checks for the current scope).

- **SDK and application code** use `STRADDLE_API_KEY` from the process environment or an approved gitignored project env file written by host-side `straddle auth write-env` (`app_env=written` or `app_env=already-set` in a matching `session=wizard-managed` handoff, refusing browser-exposed prefixes `NEXT_PUBLIC_`, `VITE_`, `PUBLIC_`, `REACT_APP_`). When `app_env=written` or `app_env=already-set` holds, do not ask for a shell export or another key.
- **CLI.** `straddle auth status --agent` with the offline field selection reports `authenticated` and `source` without sending a request. Saved CLI `sandbox` auth is a valid credential for CLI rows.
- **API MCP.** In a `session=wizard-managed` run whose offline scope matches the handoff, `api_mcp=managed-stdio-verified` or `api_mcp=managed-stdio-configured` (`straddle mcp stdio`) satisfies API MCP configuration without asking for OAuth sign-in, another key, or a shell export (explicit Production read sessions require `--env production`, reading ONLY the `production` slot with no sandbox fallback and sending `X-Straddle-Environment: production` as masked read-only). Neither a saved CLI key nor a list of MCP tools proves the MCP connection works for the selected account. When the CLI or SDK covers what the plan's writes and checks need, continue even if `straddle-api` is missing or unavailable, record the missing optional connection in details, and do not ask about `straddle-api` OAuth. Ask about `straddle-api` OAuth or client bearer auth only when the step actually uses API MCP. Never ask for a key or token value, overwrite an existing client connection, or copy a saved CLI key into another session. An OAuth-connected agent can complete a supported account read without a local `STRADDLE_API_KEY`; if the next step runs the developer's app, offer to configure the project's gitignored Sandbox env file then with separate approval. Never report OAuth as SDK access or ask an OAuth-connected developer to authenticate MCP again.
- **Existing session (`session=existing-session`).** Never assume the running session inherited Wizard's environment variables, `PATH`, or managed MCP configuration. Check only the routes this plan's writes actually need. When the existing client cannot safely use managed MCP and the CLI or SDK cannot cover the step, offer a supported CLI action or starting a new Wizard-managed session when applicable, and never ask for a key in chat.
- When a check cannot run, for example because the CLI is not installed, ask the developer to confirm presence, and record the answer as `developer-confirmed, not verified`. Record `unknown` when there is no answer.

Record, for each route the plan's writes use:

- **configured:** the environment is explicitly Sandbox with no offline conflict, and that route's credential is present, Wizard-configured (`saved-cli-sandbox`, `managed-stdio-*`, `app_env=written` or `already-set`), or developer-confirmed. Record the target as `Straddle Sandbox` or `offline synthetic localhost <exact base URL>`.
- **configuration error:** the environment is not explicit or not Sandbox, an offline conflict or Production key exists, a localhost target is missing any condition in [offline-synthetic-target.md](../references/offline-synthetic-target.md), or that route has no credential or an unknown one. Name exactly what is missing or conflicting.

A configuration error does not stop code changes to approved files, because those send no request. It does stop every Straddle request on the affected routes later in the run: no SDK call, CLI command without `--dry-run`, `straddle_get_account_context`, `straddle_api_read`, or `straddle_api_write`. Say so now, in one sentence, so the developer can fix it with the right separate approval (such as `straddle auth login`, `straddle auth write-env`, or setting env vars in their own shell) while the code work proceeds.

For a SaaS or marketplace plan, also record the acting accounts the plan names (A and B), or that they do not exist yet.

**Summary for step 2:** plan state and plan hash, integration type, SDK, notification path, the approved file list, the planned Sandbox writes, the configuration result, and the acting accounts.
