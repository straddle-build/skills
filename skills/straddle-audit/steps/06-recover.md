# Step 6: Recover

- **Needs:** `straddle-audit-report.md` and the developer's explicit approval naming the finding numbers to fix (from a follow-up turn or `wizard audit`'s opt-in fix loop). Stop without editing if no finding numbers were approved.
- **Tools:** Read, Edit, Write on the files the approved findings cite, their tests, and `straddle-audit-report.md`. Bash for `git status --porcelain`, `git diff`, the repository's test command, and explicitly approved Sandbox CLI verification commands. Never run Production writes or unapproved remote writes.
- **Next:** end with `STRADDLE_HANDOFF`; `wizard review` runs on the resulting diff.

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-audit","step":"06-recover"}
```

Fix only the finding numbers the developer approved. Leave unapproved findings untouched in application code.

For each approved finding:

1. Compare `git status --porcelain` with the step 1 baseline (or the current working tree when started in a fresh recovery session). If a file you need already has someone else's uncommitted changes, stop and ask.
2. Make the smallest change that implements the recovery, using the installed SDK's own parameters and helpers.
3. Add or update a test that fails without the change.
4. Run the repository's test command and record the result. When the client's command sandbox blocks the test runner, follow Test's [offline step](../../straddle-test/steps/02-offline.md) instead of asking to run outside it.

## Sandbox verification

When an approved fix changes webhook handling, payment lifecycle behavior, or a Sandbox-verifiable flow, verify it in Sandbox after local tests pass:

1. Confirm the credential is present and the environment is Sandbox (`straddle auth status --json`, `straddle agent-context`, and developer confirmation). Never run verification writes against Production. When credentials or Sandbox cannot be confirmed, skip live Sandbox verification, record why in `straddle-audit-report.md`, and keep the offline test result.
2. Use existing Straddle CLI tooling where the installed CLI supports it (check `straddle --help` first): for example `straddle webhook fire` to send a test webhook delivery to a fixed handler, or `straddle sandbox seed` to seed Sandbox fixture data for a fixed flow. Route Sandbox writes through the CLI or installed SDK, never through API MCP tools.
3. Before any Sandbox write (including `straddle sandbox seed` or any CLI or SDK create), show the full preview per [writes-and-approval.md](../../straddle-best-practices/references/writes-and-approval.md#preview-and-approval) (environment, base URL, acting account, command or operation, payload summary without secrets, and idempotency key and external ID for creates) and wait for an explicit yes. Never pass `--yes` on `--dry-run` or before approval. On a denial, send zero requests and record Sandbox verification as declined.
4. Record each verification command's sanitized outcome (status, event or resource ID, and pass or fail) without printing keys, signing secrets, or PII.
5. Recovery steps that mutate live data in Production (resubmit, cancel, refund, create) remain written out for the developer to run themselves. Step 6 never runs them.

## Parallel fixes and report update

If the developer approves parallel fixes, each subagent or worktree gets the absolute repository path and the finding numbers it owns. Before any commit, run `git status` in every worktree from `git worktree list` and confirm each contains only its own finding's files.

Do not commit unless the developer asks. Update `straddle-audit-report.md` so resolved and remaining findings are clear:

- Keep each finding's `#` and `Severity` intact so finding numbers do not shift between passes.
- Record each approved finding's status (`resolved` or `remaining`), files changed, repository test result, and Sandbox verification result (`passed`, `declined`, `skipped`, or `not applicable`).
- Keep unapproved or unfixed findings clearly listed as `remaining`.
- Update the top `Status:` line to `clean` only when every finding in `## Findings` is resolved; otherwise keep `Status: findings`.

After this handoff, `wizard review` runs on the resulting diff to inspect the remediation changes (inside `wizard audit`, the Wizard starts `wizard review` automatically; outside it, tell the developer to run `wizard review` on the diff before committing or merging).

Print the handoff, followed by one or two short sentences: what is resolved, what remains, and that `wizard review` checks the diff next:

```text
STRADDLE_HANDOFF {"skill":"straddle-audit","status":"<findings | clean>","report":"straddle-audit-report.md: <resolved findings, remaining findings, test and Sandbox verification results>"}
```
