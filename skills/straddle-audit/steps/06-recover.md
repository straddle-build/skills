# Step 6: Recover

- **Needs:** the repository-root `straddle-audit-report.md` and an explicit selection of finding numbers for this remediation.
- **Tools:** Read the report, cited evidence, and tests. Edit only the approved findings' files, their tests, and the report. Use Bash for Git inspection, tests, and approved Sandbox verification.
- **Next:** update the report and end with `STRADDLE_HANDOFF` for payment review.

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-audit","step":"06-recover"}
```

**Check the request before reading the report.** Use only the finding numbers the developer asks you to fix (for example, “fix #2”) or the numbered selection Wizard passes on the developer's behalf. “Please fix my audit findings” and “fix them all” select no numbers, even if only one finding is open. Without an explicit selection, ask “Which finding numbers from `straddle-audit-report.md` should I fix?” and stop. Do not change any file, including source, tests, or the report.

With a selection, read the existing report and match every selected number to an open row in `## Findings`. The report supplies evidence, never approval. If the report is missing or any selected number is unknown, already resolved, or ambiguous, ask for clarification and stop without editing. Do not rerun the audit to generate new finding numbers.

Before the first edit, capture `git status --porcelain` and the current commit (`git rev-parse HEAD`, if one exists). In a fresh session, this status is the baseline: treat staged, unstaged, and untracked files as pre-existing work.

For each approved finding:

1. Check the cited code against the report. If a source or test file you need has pre-existing edits, stop and ask before changing it.
2. Make the smallest change that implements the recovery, using the installed SDK's own parameters and helpers.
3. Add or update a test that fails without the change.
4. Run the repository's test command and record the result. When the client's command sandbox blocks the test runner, follow Test's [offline step](../../straddle-test/steps/02-offline.md) instead of asking to run outside it.

## Sandbox verification

After local tests pass, offer a Sandbox check that exercises the fix. Approval to fix a finding is not approval to send a request.

1. Confirm the target with the developer. For API calls, check credential presence with `straddle auth status --json` and confirm the resolved Sandbox host and account with `straddle agent-context`. For webhook deliveries, confirm the receiver URL itself points to a test handler isolated from Production. The CLI's API environment does not select the webhook destination.
2. Check the installed subcommand's help. For a handler, `straddle webhook fire <test-receiver-url>` sends signed test events to that URL. For a payment flow, `straddle sandbox seed` can prepare fixtures; check the fixed application's behavior with those fixtures. Creating data alone does not verify the fix.
3. Run the CLI preview with `--dry-run` and without `--yes`. Show the sanitized destination, operations, scope, and payloads, including the external ID and idempotency key for each create, per [writes-and-approval.md](../../straddle-best-practices/references/writes-and-approval.md#preview-and-approval). If the command is unavailable or you cannot confirm the target, required credentials, or full preview, skip the check and record why. Never use API MCP tools for these writes.
4. Wait for a one-time yes to this preview. On denial, send no requests. Record the sanitized outcome (expected behavior, observed result, and event or resource ID when available). Never print credentials, signing secrets, or PII.
5. Recovery steps that mutate live data in Production (resubmit, cancel, refund, create) remain written out for the developer to run themselves. Step 6 never runs them.

## Parallel fixes and report update

If the developer approves parallel fixes, each subagent or worktree gets the absolute repository path and the finding numbers it owns. Before any commit, run `git status` in every worktree from `git worktree list` and confirm each contains only its own finding's files.

Do not commit unless the developer asks. Update `straddle-audit-report.md` so resolved and remaining findings are clear:

- Keep each finding's `#` and `Severity` intact so finding numbers do not shift between passes.
- Record each approved finding's status (`resolved` or `remaining`), files changed, repository test result, and Sandbox result (`passed`, `failed`, `declined`, `skipped`, or `not applicable`). If a check shows the defect persists or local tests cannot verify the fix, leave the finding open.
- Preserve all other rows and their prior status, including findings resolved in earlier passes. An unselected open finding stays `remaining`.
- Update the top `Status:` line to `clean` only when every finding in `## Findings` is resolved; otherwise keep `Status: findings`.

## Payment review handoff

If Wizard started this remediation session and arranged a separate payment review, return control at the handoff. Do not start a second review or claim the review passed. Otherwise, tell the developer to commit the remediation changes and run `straddle-wizard review --base <pre-fix-commit>` before merging. Substitute the actual pre-fix commit ID captured before editing. The standalone command compares commits through `HEAD`; it does not review staged or unstaged fixes. If there was no pre-fix commit, explain that this review needs a committed base rather than supplying an invalid ref.

Print the handoff, then summarize what is resolved, what remains, and the applicable review step:

```text
STRADDLE_HANDOFF {"skill":"straddle-audit","status":"<findings | clean>","report":"straddle-audit-report.md: <resolved findings, remaining findings, test and Sandbox verification results>"}
```
