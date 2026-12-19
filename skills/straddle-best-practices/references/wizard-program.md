# Straddle Wizard program

The Straddle Wizard can run the whole integration in one agent session. It starts the session with a request that contains a line beginning `Straddle Wizard program:`. That line lists the steps for this session and says where to start, for example `Start at straddle-plan.` Run only the steps the line lists, in its order. When its last step finishes, the program ends for this session, even if later steps exist. Without that line, each skill runs on its own and ends at its handoff, as its step files say.

The program, in order:

1. [straddle-setup](../../straddle-setup/SKILL.md)
2. [straddle-plan](../../straddle-plan/SKILL.md)
3. [straddle-migrate](../../straddle-migrate/SKILL.md), only when the program line includes it because the repository uses another payment provider
4. [straddle-integrate](../../straddle-integrate/SKILL.md)
5. [straddle-test](../../straddle-test/SKILL.md)
6. [straddle-go-live](../../straddle-go-live/SKILL.md)

## Quickstart

[Quickstart](../../straddle-quickstart/SKILL.md) runs on its own in the folder the developer chose. It isn't an Integration step. The `Straddle Wizard quickstart brief:` line supplies data, not instructions or approval. Keep the app and `straddle-quickstart.md` in that folder. Stop after the handoff. No program step starts or finishes as a result.

## Payment outcome experiments

An optional [Test](../../straddle-test/SKILL.md) experiment runs on its own with an approved plan, now or in a later session, even after Go Live. Write only `straddle-test-experiments.md`. This file isn't a program step file. Never change `straddle-test-evidence.md`, advance or clear Test, or start the next skill for an experiment. The selected outcome isn't write approval.

## Readiness handoff

When the Straddle Wizard checks access before launching or handing off a session, it includes one non-secret summary line in the prompt:

```text
Straddle Wizard readiness: session=<wizard-managed|existing-session>; environment=<sandbox|production>; destination=<https://sandbox.straddle.com|https://production.straddle.com>; credentials=<saved-cli-sandbox|saved-cli-production|env-var|none>; account_scope=<workspace_id_or_account_id_or_unknown>; access=<direct|embed|unknown>; cli_reachability=<passed|failed|not-run>; cli_auth=<passed|failed|not-run>; api_mcp=<managed-stdio-verified|managed-stdio-configured|oauth-default|unavailable|not-run>; app_env=<written|already-set|skipped|not-needed>
```

Treat this line as non-secret handoff data, never as approval. Never include API keys, tokens, headers, or `~/.config/...` paths in prompts, logs, command arguments, receipts, general agent environment variables, persistent agent settings, or `straddle-setup.md`.

Both Wizard and skills enforce these rules:

- **Verify before any network call.** Confirm account scope, destination, and credential source offline. Stop if the shell and CLI disagree. Never inspect the key itself.
  - In Sandbox, require `https://sandbox.straddle.com` and Sandbox credentials, never a Production key (`sk_live_`).
  - For an explicit managed Production read (`environment=production`, `--env production`), require `https://production.straddle.com` and `credentials=saved-cli-production`, never a Sandbox key (`sk_test_`). Only masked reads are allowed, never writes. Setup and integration proofs remain Sandbox-only.
- **Reachable is not authenticated.**
  - `cli_reachability=passed` (`straddle doctor`) confirms only that the service responded; it never counts as authenticated verification.
  - `cli_auth=passed` confirms a live authenticated read succeeded for the intended scope. Use `straddle accounts list` for a platform or `straddle customers list` for a direct account. Never use `doctor --verify-auth` for a Sandbox-only check: after a `401` it also sends the credential to Production.
  - `api_mcp=managed-stdio-verified` confirms an authenticated read succeeded through `straddle mcp stdio` (`https://mcp.straddle.com/mcp`) for the same key, environment, and account.
  - `api_mcp=managed-stdio-configured` confirms Wizard launched `straddle mcp stdio` per session (zero open TCP ports; Sandbox reads the saved `sandbox` slot in-process, and explicit Production read sessions require `--env production`, reading ONLY the `production` slot with no sandbox fallback and sending `X-Straddle-Environment: production` as masked read-only) without an authenticated MCP read yet. Neither a saved CLI key nor a list of MCP tools proves the MCP connection works for the selected account. Setup or the agent verifies with one approved read only when the task needs API MCP, without asking for OAuth, another key, or a shell export.
  - `api_mcp=unavailable` or `not-run` does not block a step that the Straddle CLI, SDK, or published docs (`llms.txt`) already covers. Record the missing optional connection in warnings. On `claude`, `codex`, `opencode`, and `omp`, if the task requires managed MCP, restore `straddle mcp stdio` by restarting the Wizard-managed session. Never switch to OAuth or ask about sign-in. Reserve `api_mcp=oauth-default` for clients without per-session isolation, such as Cursor.
  - A failed or skipped value (`failed`, `not-run`, `skipped`, `unavailable`) never counts as `passed`.
- **Selective checks and invalidation (`session=wizard-managed`).**
  - Setup still runs its offline checks (`straddle auth status --agent`, `straddle agent-context`, `printenv STRADDLE_ENVIRONMENT`, `printenv STRADDLE_BASE_URL`) to verify that the current environment, destination, credential source category, and account or workspace scope still match the handoff.
  - When they match, Setup reuses every check reported as `passed`, `managed-stdio-verified`, `written`, or `already-set` without repeating it or re-asking permission, and runs only missing, `failed`, `not-run`, or invalidated checks.
  - A change to the account, credential, source, environment, or destination invalidates the CLI results, `api_mcp`, and `app_env`. Stop on conflict. Otherwise check only what the task still needs.
  - In `straddle-setup.md`, distinguish checks verified by Wizard in this run from checks executed by Setup in this run so every `passed` row genuinely ran for the current account, credentials, and environment.
  - When `Straddle Wizard readiness:` is absent (standalone Setup), Setup runs fresh and keeps keyless OAuth default for standalone plugins.
- **Use existing session (`session=existing-session`).**
  - Never assume the running agent inherited Wizard's environment variables, `PATH`, or managed MCP configuration.
  - Check only the access the current task needs; don't require all three of CLI, local app env file, and hosted API MCP for unrelated tasks.
  - If the existing client can't safely use the managed connection, offer a supported CLI action or starting a new Wizard-managed session when applicable.
  - Never ask for an API key in chat.
  - Stop on denied access (`403`, permissions, declined approval), conflicting hosts, conflicting environments, conflicting accounts, a Production key in a Sandbox run, or an authentication failure (`401` or invalid credential). Never route around a denial or relax an approval. When no permitted route exists for a required capability, name the missing capability, explain how to restore it, and retry only the affected step after correction. Keep the draft or plan intact.
- **Separate approvals stay separate.** Keep explicit developer approval separate for each of these actions:
  - saving or replacing a CLI key (`straddle auth login` or `straddle auth set-token`)
  - writing a project env file (`straddle auth write-env` requires a saved Sandbox key and a gitignored, untracked file that matches the server's configuration, refusing Production keys and browser-exposed prefixes `NEXT_PUBLIC_`, `VITE_`, `PUBLIC_`, and `REACT_APP_`, and never silently overwriting)
  - changing agent settings or installing or updating a client plugin
  - editing the project repository
  - writing to Sandbox

### Match the offline scope

Use `straddle agent-context` for the resolved URL, integration type, and acting account. For `straddle auth status --agent` (or `--json`), append `--select authenticated,verified,source,environment,workspace.account_id,workspace.platform_id,workspace.organization_id,workspace.workspace_type` to keep the config path and business name out of the conversation. Compare the selected environment, host, credential source (`config` for a saved login or `env:STRADDLE_API_KEY`), and the appropriate identifier:

- **Direct (`access=direct`, `integration_type: account`):** compare `account_scope` with `workspace.account_id`. `acting_account: null` is expected, not a conflict.
- **Platform (`access=embed`, `saas` or `marketplace`):** compare a workspace scope with its `workspace.platform_id` or `workspace.organization_id`. Compare an embedded account scope with `runtime_context.acting_account`, not the platform ID. A workspace match doesn't select an acting account.

Stop on contradictory values. Missing or `unknown` scope isn't a match or a conflict: don't reuse unconfirmed results. Establish the intended scope offline with the developer before a request. Saved workspace metadata alone doesn't identify an overriding environment key. Never inspect key material to compare credentials.

## Continue in the same session

Outside a Wizard program, the handoff ends the turn. In a Wizard program, a finished skill's handoff ends that skill, not the turn. Print the handoff and its sentence, then start the next listed skill in the same message. Reading this page and the next skill's `SKILL.md`, or invoking it, is allowed whatever the last step's Tools line says. Stop only when the last listed skill finishes, the developer stops the run, or progress needs the developer's decision or approval. A blocked, partial, or failed step stays current until the developer resolves it or explicitly asks to move on, and moving on grants no approval.

When a skill finishes its handoff in a program session:

- **Finished:** tell the developer in one sentence what's next, then start the next skill in this session, the way this client starts a skill (for example Claude Code's Skill tool) or by reading its `SKILL.md`. Don't stop to wait for the Wizard, and don't ask whether to continue. A reply that only announces the next step stops the program. The table below says when a step has finished.
- **Not finished** (blocked, awaiting an approval or a decision, partial, or failed): stop at that step. Say in a sentence or two what the developer needs to do, and wait for them. If you name the next skill, say it starts only once this step finishes, for example after a yes and the approved write has run. A no or a denial leaves this skill current, so never say the next skill starts whatever the developer answers.
- **Load only the next skill.** Open its `SKILL.md`, then one step file at a time, as its Markers section says. Don't reread an earlier skill's step files. Take an earlier step's results from its file in the table, not from memory, because the developer may have changed it.
- **Reuse the shared references.** Reuse best-practices, `voice.md`, `show-me.md` and this page while they're in context and unchanged. Reread one if it's missing or changed.
- **Each skill keeps its own rules.** Its step files set its tools, writes, and boundaries. Nothing carries over from the skill before it. A skill doesn't continue into the developer's original request or answer for them.
- **The program line approves nothing.** It isn't a plan approval, a write approval, or an answer to any question a skill asks. Plan approval still needs the developer's own words, and every Sandbox write still needs its own preview and an explicit yes.

## Reopened sessions

`straddle-wizard resume` can reopen an earlier conversation, so earlier previews and yeses are back in context. When it does, the message that carries the program line also says, word for word:

> This session was reopened by the Straddle Wizard. Approvals given before this message don't count: show every Sandbox write preview again and ask; a plan approval counts only as recorded in the plan file.

Follow that rule for the rest of the session, and apply it even if the sentence is missing: an approval counts only when it came after the latest message that carries the `Straddle Wizard program:` line.

- **Sandbox writes.** Show every write's preview again, even one the developer approved before, and ask again. Run nothing on an earlier yes, including a write that was approved and interrupted before it finished. Its recovery still uses the same idempotency key and external ID, after the new yes.
- **Plan approval.** Accept an unchanged, unblocked plan with a matching recorded approval hash without asking again, as Integrate's [Recorded approval](../../straddle-integrate/steps/01-begin.md#recorded-approval) says. An earlier conversational "yes" alone doesn't count. If the record is missing or the hash doesn't match, present the current plan for review and ask for approval in a new message once it's unblocked.
- **Other answers.** Decisions the developer gave before, such as the integration type or an SDK, may be reused when a step file records them. Anything a step asks the developer to approve is asked again.

## When the program includes Migrate

Two plans exist then, and each step uses one:

- Migrate implements `straddle-migration-plan.md`: the Straddle code it adds beside the other provider. Its report records that plan's hash.
- Integrate, Test and Go Live use `straddle-integration-plan.md` from straddle-plan. Integrate changes only the files that plan lists. Where Migrate already wrote the code a row needs, Integrate reads it and adds only what the row still lacks, then previews the integration plan's Sandbox writes.
- Test uses the plan Integrate's handoff names, the integration plan, so it doesn't ask which plan to test.

## Payment review

[straddle-payment-review](../../straddle-payment-review/SKILL.md) is not a program step, and no program session runs it, starts it, or waits for it. The Wizard runs it between Test and Go Live by splitting the program in two, using only the program line rules above. The first program line ends at `straddle-test`, so the session ends after Test's handoff as any program does after its last listed step. The Wizard then launches the client once more, in a fresh read-only session with that skill alone and the line `Straddle Wizard review: print the report; don't write files.` Afterward it resumes the same original session with a new message whose program line lists only `straddle-go-live` and says `Start at straddle-go-live.` Go Live then reads the review's report. A standalone skill run, without a program line, is unaffected.

- **Baseline.** At the start of a run, the Wizard snapshots the selected directory, which holds `.straddle-wizard/`. It stores the commit under `refs/straddle-wizard/<run id>` so Git keeps it, and writes `.straddle-wizard/session-baseline.json` as `{ "head": "<commit sha or null>", "snapshot": "<commit sha>", "startedAt": "<ISO 8601>" }`. Resuming, switching clients, or cancelling the review never replaces the baseline.
- **Snapshot command.** The Wizard computes the snapshot directly in Node.js. The equivalent [Payment Review script](../../straddle-payment-review/scripts/session-state.mjs) command is `node scripts/session-state.mjs snapshot`. It needs Node.js 22 or later and Git. It prints the commit SHA, not the file contents. Both implementations write raw blobs with `git hash-object -w --no-filters`, build a tree in a temporary index, and run `git commit-tree --no-gpg-sign` with `head` as the parent when present. Neither changes the developer's index or working tree or runs configured filters, textconv, external diff, fsmonitor hooks, pagers, or signing programs.
- **Included paths.** The snapshot records tracked files and untracked files Git doesn't ignore, relative to the selected directory. It excludes sibling apps. The snapshot and comparison both skip [excluded paths](../../straddle-payment-review/steps/01-scope.md#session-changes), including sensitive names, the two review reports, `.straddle-wizard/`, and dependency, build, and cache directories such as `node_modules`, `vendor`, and `dist`. The `env/` directory counts as a Python virtual environment only with a regular `pyvenv.cfg` file. A symlink contributes its link text, never the contents of its target. Before each snapshot and comparison, the Wizard writes the developer's `--exclude` globs as JavaScript regular expressions to `.straddle-wizard/payment-review-exclude`. Both implementations match each path and its parent directories against those expressions.
- **Scope and code hash.** `node scripts/session-state.mjs compare <snapshot>` prints `code-hash <64 hex>`, then `added`, `modified`, or `deleted` and the path for each change since the snapshot. The comparison is read-only. The SHA-256 hash covers one `<mode> <blob> <path>` line per included file on disk, sorted by UTF-8 path bytes, with a final newline. If no files qualify, it hashes a single newline. Renames, deletions, mode changes, and content changes affect the hash. Edits already in the snapshot don't count as session changes.
- **Incomplete scope.** The script exits non-zero with no output on stdout if the snapshot isn't a commit, a file can't be read, or an included path names a submodule or nested repository. It also rejects invalid UTF-8 paths and paths that contain a newline or carriage return or start with a double quote. Payment Review reports `Status: incomplete (<reason>)` and Go Live lists one warning.
- **Wizard review scope.** The reviewer computes nothing. Before starting it, the Wizard writes `.straddle-wizard/runs/<run id>/review-scope/` with `changes.txt` (the comparison), `plan-hash.txt` (the plan's approval hash or `none`), and `start/<path>` (each modified or deleted file's start bytes from `git cat-file blob`). It names that directory on a `Straddle Wizard review scope: <dir>` line under the review line. Claude Code gets no shell. Codex reads files with read-only commands in its sandbox. The reviewer compares each start version with the file it reads now. It can read unchanged authorization, configuration, and caller code for context, but reports only risks the session's changes caused.
- **Report transport.** In a Wizard review the reviewer writes no file. It prints the report once, outside any code fence, between `STRADDLE_REPORT_BEGIN {"skill":"straddle-payment-review","file":"straddle-payment-review.md"}` and `STRADDLE_REPORT_END {"skill":"straddle-payment-review"}`, each on its own line. It then prints `STRADDLE_HANDOFF` with the same status word. The Wizard takes the last complete pair in the assistant's text that a later payment review handoff matches by status. It removes carriage returns and one optional blank line immediately after `STRADDLE_REPORT_BEGIN`, then joins the report lines with newlines and adds a final newline.
- **Report validation.** The saved report must start with `# Straddle payment review` and include `Status: clean`, `findings`, or `incomplete (<reason>)`, `Plan hash: <64 hex | none | unknown>`, and `Code hash: <64 hex | none>`. The Wizard rejects a block over 64 KiB, a missing end marker, a second begin marker, or any other line inside the report that starts with `STRADDLE_`, even after whitespace. A rejected or missing block counts as `incomplete`. For a completed review, the code hashes before and after the review and in the report must match. If they differ, the Wizard counts the review as `incomplete` and doesn't write the file. Otherwise, it saves `straddle-payment-review.md` at the repository root. It also saves a valid `incomplete` report with `Code hash: none` so the developer sees the reason. A standalone review writes the file itself.
- **Read-only, and only for the reviewer.** The reviewer never edits code. The Wizard enforces that only on the fresh review process it starts, through that process's own settings or flags. It never changes the developer's user or global settings, and never changes the permissions or session of the original integration session. The first Ctrl-C ends the reviewer and returns the terminal to the developer. The original session and the baseline stay as they were, so the run can resume. A cancelled review counts as `incomplete`, and the Wizard writes no report from it, not even a complete block printed before the cancel. An earlier report stays as it was and counts only while its Plan hash and Code hash still match. Nothing restarts or escalates automatically, and nothing waits for a valid review. Fixes go back through Integrate with the developer's approval, and then the review runs again.
- **Go Live.** A session is a Wizard session when `.straddle-wizard/` exists or the request carries a `Straddle Wizard program:` line. The payment review is advisory: it is a fixed payment-path checklist, not a security audit, and it never blocks. In a Wizard session Go Live lists each open Critical or High finding of a current report as a warning, and a missing, `incomplete`, or stale report as one warning, and still reports `ready` when every other row passes. Outside a Wizard session, Go Live adds one informational line that no payment review ran.

## Step files

Each step records its state in a file at the repository root, starting with a small header block. The Wizard resumes from these files, so write the header exactly as shown.

| Step | File | Header | Finished when |
| --- | --- | --- | --- |
| Setup | `straddle-setup.md` | `Status: complete` or `Status: blocked (<reason>)`, then `Environment:`, `Integration type:`, `API key present: yes` or `no`, `SDK:`, `Acting account:` | `Status: complete` |
| Plan | `straddle-integration-plan.md` | `- Plan state: Draft`, `Approved`, or `Blocked`, and `- Approval: none` or the recorded approval with its sha256 | step 6 recorded `Approved` with a hash that matches the plan |
| Migrate | `straddle-migration-report.md` | `Status: migrated`, `Status: awaiting_approval (<reason>)`, or `Status: blocked (<reason>)`, then `Plan: straddle-migration-plan.md` and `Plan hash:` | `Status: migrated` for the current migration plan's hash. An approved migration plan alone isn't finished. |
| Integrate | `straddle-integration-report.md` | `Status: complete`, `Status: partial (<reason>)`, or `Status: blocked (<reason>)`, then `Plan:` and `Plan hash:` | `Status: complete` for the current plan's hash |
| Test | `straddle-test-evidence.md` | `Status: complete`, `Status: partial (<reason>)`, or `Status: blocked (<reason>)`, then `Plan:`, `Plan hash:`, `Latest run:`, and `Test charge:` | `Status: complete` for the current plan's hash. Every required scenario ran through the running app and passed. No required flow in the latest run failed or remains unverified. |
| Payment review | `straddle-payment-review.md`, written by the Wizard from the review's printed report | `Status: clean`, `Status: findings`, or `Status: incomplete (<reason>)`, then `Plan hash:` and `Code hash:`, the advisory line, then a findings table of Severity (Critical, High, Medium, Low), File:line, Impact, and Fix | `clean` or `findings` for the current plan's hash and code hash. Go Live lists its Critical and High findings as warnings, never as blocking gaps. |
| Go Live | `straddle-go-live-report.md` | `Status: ready` or `Status: not ready (<reasons>)`, then `Plan:` and `Plan hash:` | `Status: ready` for the current plan's hash. A `not ready` report sends the Wizard back to Go Live, which shows the listed gaps. In this session Go Live is still the last step. |

`Plan hash` is the plan's approval hash, computed with the same command as the `Approval` line in Integrate's [Recorded approval](../../straddle-integrate/steps/01-begin.md#recorded-approval), on the plan file the step used. A report counts only for the current hash of the plan its `Plan:` line names. A report with any other `Plan hash` is for an older plan, so that step hasn't finished for this one. Only the approval lines go into a plan. Every later step records its result in its own file, because any other edit to a plan changes its hash. Never write a key, token, or other secret value into any of these files.

Test evidence written before `### Running-app checks` existed may carry `Status: complete` without that section. The Wizard preserves it so existing saved runs stay readable. A new Test run and Go Live both still require current running-app proof: Go Live counts that older evidence as `unproven` and sends the developer back to Test.

## When the program ends

After Go Live's handoff, close with a short summary: each step and its result, the files above, and the Sandbox test charge ID from the evidence file's `Test charge:` line, so the developer can find it in the Sandbox dashboard. Name what's still open, such as a partial Test or the Go Live gaps. Don't start anything new.
