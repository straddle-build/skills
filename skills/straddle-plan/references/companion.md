# Wizard Companion for Claude Code

Use Companion only when the developer explicitly asks to connect during the interview or after a Wizard handoff. The handoff alone isn't consent. Before opening a pane, give this disclosure in chat:

> Wizard and Claude Code share the project path, active question, flow steps, and selected option. Wizard reads confirmed decisions and plan approval status from disk. The panes never exchange credentials, API keys, raw keystrokes, full transcripts, or approvals for plans or Sandbox writes. You can keep answering in chat.

Only this opt-in permits the extra `Bash` and `Monitor` calls below. Use the same live Claude Code session and project root throughout. Let commands inherit `CLAUDE_CODE_SESSION_ID` and `CLAUDE_PID`. Never supply them yourself, ask for a pairing code, change Claude Code settings, or start another agent.

## Build the current question

Log the question as `open` in `straddle-integration-plan.md` before sending it. Match the number, options, and recommendation in [step 1](../steps/01-decisions.md). For every choice, build `steps` from the files, endpoints, and providers you found in this repository. Distinguish existing code from proposed changes. Never include secrets or personal data.

For example, if checkout already uses Plaid Link with processor tokens, compare these two paths. Replace the example files and steps with the developer's own flow:

```json
{
  "question": {
    "id": "bank-link",
    "number": "Q2",
    "title": "Bank connection",
    "prompt": "Should checkout keep Plaid Link or switch to the Bridge widget?",
    "recommendedOptionId": "link",
    "options": [
      {
        "id": "link",
        "label": "Keep Plaid Link",
        "summary": "Keep the existing checkout experience.",
        "tradeoffs": ["Maintain the Plaid integration."],
        "steps": [
          {"id": "checkout", "title": "Link a bank", "detail": "Keep Link in Checkout.tsx."},
          {"id": "save", "title": "Create a paykey", "detail": "In banks.ts, pass the processor token to createPlaidPaykey.", "object": "paykey"}
        ]
      },
      {
        "id": "bridge",
        "label": "Switch to Bridge",
        "summary": "Use Straddle's bank connection experience.",
        "tradeoffs": ["Replace the Link component."],
        "steps": [
          {"id": "start", "title": "Start a session", "detail": "Have banks.ts request a Bridge session."},
          {"id": "checkout", "title": "Link a bank", "detail": "Open the Bridge widget in Checkout.tsx instead of Link.", "object": "paykey"}
        ]
      }
    ]
  }
}
```

Use only these fields. `number`, `recommendedOptionId`, `summary`, `tradeoffs`, and `object` are optional. Match `recommendedOptionId` to an option. IDs and `number` must match `^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$`. Give each list unique IDs. Include 1 to 64 options, 1 to 64 steps per option, and at most 64 tradeoffs per option. Keep prose strings nonblank and at most 4,096 characters each. Keep the message under 64 KiB.

## Open the pane and receive answers

Run `straddle-wizard companion open --client claude --json` with the current question JSON on stdin, even mid-interview. Pass JSON as data, never as shell code. Use the returned `status`:

- `connected` means the pane is ready. Start receiving now.
- `fallback` means the pane hasn't attached. Repeat the disclosure. Tell the developer to run the returned `fallbackCommand`, or that command with `--plain`, in another terminal pane in the same project directory, check the session and path, and choose **Allow**, or keep answering in chat. If `fallbackCommand` is absent, use `straddle-wizard` or `straddle-wizard --plain`. Start receiving now, without waiting for attachment.
- `unsupported` or an error means to explain why Companion isn't available and continue the same interview in chat.

For either active run, keep the returned `runId` and `revision` in this session. If the working directory can change, add `--dir <repo>` with the quoted project root to every command. Read one JSON event per line and ignore other runs. Keep one receiver active without blocking chat:

- Use `Monitor` with `straddle-wizard companion receive <runId>`. Restart it on timeout. A timeout isn't a disconnect.
- If `Monitor` is unavailable or doesn't inherit the session, use `Bash` with `run_in_background: true` and `straddle-wizard companion receive <runId> --once`. Restart it after handling each selection. Startup also delivers a pending selection.

## Keep both panes on the same decision

For each update, run `straddle-wizard companion sync <runId> <revision> --json` with JSON on stdin. Use the latest returned `revision`. Sending a `question` (including `null`) advances the revision, binds it to the plan's current SHA-256, and clears any pending selection. Send the next question only after saving its open row. Send `{"question":null}` at the interview summary or when moving to step 2.

If the developer asks to preview an option in chat, send `{"kind":"preview","optionId":"bridge"}` with the requested option ID. This changes the diagram without answering, editing the plan, or advancing the revision.

Chat answers and corrections always take precedence over queued selections, even if the developer corrects Q1 while Q2 stays open. Discard the queued selection and immediately sync `{"question":null}`. Follow [step 1](../steps/01-decisions.md#before-asking-anything) to clear any prior approval and replace the Approved view before editing decisions. Record the chat changes, then sync the next eligible question, keeping its original number if still open.

For a `selection` event from this run with no competing chat answer, take these steps in order, never in parallel:

1. Read `straddle-integration-plan.md`. Keep the entire `## Decisions` block exactly as read.
2. Run `straddle-wizard companion check <runId> <revision> --json` with the event's revision. Require exit 0, `valid: true`, and matching `revision`, `questionId`, `optionId`, and `optionLabel` for the event and current open question.
3. Edit `straddle-integration-plan.md` only if chat hasn't superseded the answer. Match the entire previous `## Decisions` block as the old text, never just the open row. Record the verified choice as a developer answer with its reason. Preserve every other decision.
4. Sync the next open question or `{"question":null}` using the checked revision. Advance in chat without asking the settled question again.

On `valid: false`, a mismatch, or an edit conflict, discard the selection. Reread the plan and sync the current open question using the latest revision from Wizard. Never retry the stale edit. If a chat correction arrived, handle it first.

## Finish or disconnect

Connecting, previewing, and selecting never approve the plan, code edits, or Sandbox writes. Only the developer can approve the reviewed draft explicitly in Claude Code chat. After [step 6](../steps/06-show-me.md) records `- Plan state: Approved` and the approval hash and refreshes `straddle-plan-visual.html`, sync `{"question":null}`. Wizard verifies the on-disk approval hash and displays **Approved**.

On `declined`, `disconnected`, or an unrecoverable command error, stop receiving and report the interruption. Keep all confirmed decisions in `straddle-integration-plan.md`. Resume the same open question in chat with its original number, or continue the current review. Don't reopen the pane automatically.

On a clean exit or `STRADDLE_ABORT`, sync `{"kind":"detach"}` if the run is still active.
