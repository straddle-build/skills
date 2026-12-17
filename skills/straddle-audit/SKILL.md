---
name: straddle-audit
description: Review or troubleshoot the code of an existing Straddle integration. Use when a developer asks to audit, review, check, or debug their Straddle code, asks "is our Straddle integration right", or reports a failing Straddle request, 401/403/422 error, wrong account, missing or duplicate webhook, or stuck charge status in their app and wants the code checked. Finds contract, account-scope, SDK, notification, and safety drift, triages every hypothesis against the installed SDK source and the API contract, and reports a findings table with severity, file:line, and confidence plus concrete recovery steps. Changes code only after the developer approves a specific finding. Standalone questions about how Straddle payments, statuses, or webhooks behave belong to straddle-ask.
metadata:
  version: "0.1.0"
  audit-area: full
---

# Straddle Audit

Audit the Straddle integration in the repository in the current working directory, and help recover from a reported failure. Audit replaces the older Diagnose program.

Read [straddle-best-practices](../straddle-best-practices/SKILL.md) first. Its rules on credentials, environments, account scope, idempotency, the fourteen SDK/CLI-only operations, notifications, and missing configuration apply to every step and are the baseline the audit checks against.

Write developer-facing replies in the [Straddle voice](../straddle-best-practices/references/voice.md); safety text and markers stay exact.

## Boundaries

- **Findings are hypotheses.** A pattern in the code is a hypothesis until you have checked it against the SDK version actually installed in the dependency tree and against the API contract. Downgrade or drop a hypothesis the installed source contradicts, and say so.
- **Report before changing.** Steps 1 to 5 are a read-only audit on application source code. They write only `straddle-audit-report.md` and end with `STRADDLE_HANDOFF`. Step 6 (`steps/06-recover.md`) is a separate opt-in remediation phase that edits code only for findings the developer explicitly approves by number.
- **Sanitized context.** Collect error messages, status codes, `Request-Id` and `Correlation-Id` values, SDK and CLI versions, and the runtime environment. Strip keys, tokens, signing secrets, account and routing numbers, and customer PII before quoting anything. Never open `.env*`, private keys, credential stores, or CLI config files.
- **Configuration before requests.** A Straddle read is optional context, never required for a finding. Before one, confirm the key is present and the environment explicit; when either is missing, report a configuration error, send nothing, and continue the audit offline through `straddle-audit-report.md`. Reads use permitted operations only, never the fourteen SDK/CLI-only operations and never unmask or reveal.
- **Remote writes.** Steps 1 to 5 never send remote writes. In step 6, opt-in Sandbox verification (such as `straddle webhook fire` or `straddle sandbox seed`) runs only after confirming Sandbox, showing the full preview, and receiving explicit developer approval per [writes-and-approval.md](../straddle-best-practices/references/writes-and-approval.md#preview-and-approval). Never run Production writes: recovery steps that mutate live data (resubmit, cancel, refund, create) stay written out for the developer to run through the SDK or CLI with their own preview and approval.
- **Parallel work.** If the developer approves splitting fixes across subagents or worktrees, give each one the absolute repository path, and run `git status` in every worktree before any commit.

## Gotchas

- Check the installed SDK before flagging a missing header. An account option can set `Straddle-Account-Id` outside the call site.
- Trace a duplicate webhook through the handler. Repeated delivery alone doesn't prove the app fulfilled an order twice.

## Steps

Choose the entry point from the request:

- **Audit:** open steps 1 to 5 in order. Stop after the report and handoff. An existing report is not approval to edit code.
- **Fix findings from an existing audit:** open [steps/06-recover.md](steps/06-recover.md) directly. Use the repository-root `straddle-audit-report.md`; do not repeat steps 1 to 5 or regenerate the report. Proceed only with finding numbers the developer explicitly asks to fix or that Wizard explicitly passes as the developer's selection. “Fix my audit findings” selects no numbers. Ask which finding numbers to fix and stop without changing source, tests, or the report.

1. [steps/01-begin.md](steps/01-begin.md): scope, reported symptom, working-tree baseline.
2. [steps/02-context.md](steps/02-context.md): sanitized runtime context and installed versions.
3. [steps/03-hypotheses.md](steps/03-hypotheses.md): scan with [references/checks.md](references/checks.md).
4. [steps/04-triage.md](steps/04-triage.md): confirm or drop each hypothesis against the installed SDK and the contract.
5. [steps/05-report.md](steps/05-report.md): findings table with severity, confidence, and recovery steps in `straddle-audit-report.md`, ending the read-only audit with `STRADDLE_HANDOFF`.
6. [steps/06-recover.md](steps/06-recover.md): fix the selected findings, run tests, offer Sandbox verification, update the report, and hand off for payment review.

## Markers

Print each marker on its own line, exactly as shown, with one-line JSON. Open one step file at a time, starting at the entry point above. Read the step file, then print its `STRADDLE_PROGRESS` marker immediately, before any other tool call, including reading a reference, the report, or the next step file. Do not read ahead, skip an audit step, save markers up, or print them after the work or in the final report.

```text
STRADDLE_PROGRESS {"skill":"straddle-audit","step":"04-triage"}
STRADDLE_ABORT {"skill":"straddle-audit","step":"01-begin","reason":"no Straddle integration found"}
STRADDLE_HANDOFF {"skill":"straddle-audit","status":"findings","report":"straddle-audit-report.md: <one-paragraph summary>"}
```

Use `findings` while any report finding remains open, including one marked unverifiable; `clean` when no finding remains open; and `blocked` when the audit could not read the integration. Emit `STRADDLE_ABORT` when the repository has no Straddle code or the developer stops. Steps 5 and 6 each end their own phase with `STRADDLE_HANDOFF`.
