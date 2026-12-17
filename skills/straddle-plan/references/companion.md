# Wizard Companion for Claude Code, Codex, and OMP

Use Companion only when the developer explicitly asks to connect during the interview or after a Wizard handoff. The handoff alone isn't consent. Before opening a pane, give this disclosure in chat:

> Wizard and your agent share the project path, active question, flow steps, and selected option. Wizard reads confirmed decisions and plan approval status from disk. The panes never exchange credentials, API keys, raw keystrokes, full transcripts, or approvals for plans or Sandbox writes. You can keep answering in chat.

Only this opt-in permits the extra calls below. Use the same live session and project root throughout. Never supply session or process IDs yourself, ask for a pairing code, change agent settings, or start another agent.

- In Claude Code, use `Bash` and `Monitor`. Let commands inherit `CLAUDE_CODE_SESSION_ID` and `CLAUDE_PID`.
- Codex CLI supports Companion on macOS and Linux, not native Windows. Let shell commands inherit `CODEX_THREAD_ID` and `CODEX_SESSION_ID` when present. Ask the developer to approve running Companion commands outside the sandbox so Wizard can verify the live Codex process and use a private mailbox outside the repository. On native Windows or if the developer prefers to stay in the sandbox, continue Plan in chat.
- Oh My Pi (OMP 19.4.9) supports Companion on macOS and Linux, not native Windows. Use an async `bash` tool call with a `notify` regex to receive events. Let commands inherit `PI_SESSION_ID`, `PI_TERMINAL_OWNER_PID`, and `OMP_BASH_SESSION`. On native Windows, continue Plan in chat.

## Build the current question

Log the question as `open` in `straddle-integration-plan.md` before sending it. Match the number, options, and recommendation in [step 1](../steps/01-decisions.md). Send only business and payment decisions (or a triggered default) as Companion questions; don't send routine supported engineering defaults as Companion questions unless a concrete trigger in [step 1](../steps/01-decisions.md#supported-defaults) fires. For every choice, build `steps` from the files, endpoints, and providers you found in this repository. Distinguish existing code from proposed changes. Never include secrets or personal data.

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

In Claude Code, run `straddle-wizard companion open --client claude --json`. In Codex, run `straddle-wizard companion open --client codex --json` outside the sandbox. In OMP, run `straddle-wizard companion open --client omp --json`. Pass the current question JSON on stdin, even mid-interview. Pass JSON as data, never as shell code. Use the returned `status`:

- `connected` means the pane is ready.
- `fallback` means the pane hasn't attached. Repeat the disclosure. Tell the developer to run the returned `fallbackCommand`, or that command with `--plain`, in another terminal pane in the same project directory, check the session and path, and choose **Allow**, or keep answering in chat. If `fallbackCommand` is absent, use `straddle-wizard` or `straddle-wizard --plain`. In Claude Code and OMP, start receiving immediately, without waiting for attachment. In Codex, end the turn.
- `unsupported` or an error means to explain why Companion isn't available and continue the same interview in chat.

For either active run, keep the returned `runId` and `revision` in this session. Ignore other runs. Pass the same `--client` value you used with `open` to every later Companion command, so Wizard still finds this session when the shell also carries the other agent's variables. If the working directory can change, add `--dir <repo>` with the quoted project root to every command.

### Codex

For `connected` or `fallback`, end the turn. Don't use `Monitor`, a background shell receiver, or a subagent in Codex. They can't wake an idle session. When the developer selects an option, declines, or disconnects, Wizard uses `codex queue` to wake the original Codex thread without replacing a draft prompt. If Wizard reports it couldn't wake Codex, the developer can tell Codex to check Companion or answer in chat.

### Claude Code

Read one JSON event per line. Keep one receiver active without blocking chat:

- Use `Monitor` with `straddle-wizard companion receive <runId> --client claude`. Restart it on timeout. A timeout isn't a disconnect.
- If `Monitor` is unavailable or doesn't inherit the session, use `Bash` with `run_in_background: true` and `straddle-wizard companion receive <runId> --client claude --once`. Restart it after handling each selection. Startup also delivers a pending selection.

### OMP

For `connected` or `fallback`, start one `bash` receiver with `straddle-wizard companion receive <runId> --client omp`, `async: true`, and `notify: '^\{"event":'`. End the turn without calling `wait`. Each matching JSON line wakes OMP without replacing a draft prompt. Restart the receiver on timeout. A timeout isn't a disconnect.

When the receiver ends, OMP replays earlier stdout lines in the completion output. Handle the terminal `declined` or `disconnected` event first. Ignore replayed `selection` lines for revisions you've already handled.

## Keep both panes on the same decision

For each update, send JSON on stdin. In OMP, run `straddle-wizard companion sync <runId> <revision> --client omp --json`. Run `straddle-wizard companion sync <runId> <revision> --client claude --json` in Claude Code, or `straddle-wizard companion sync <runId> <revision> --client codex --json` outside the sandbox in Codex.

Use the latest returned `revision`. Sending a `question` (including `null`) advances the revision, binds it to the plan's current SHA-256, and clears any pending selection. Send the next question only after saving its open row. Every open question you ask in chat must also be the question shown in the pane. Send `{"question":null}` and stop there only at the interview summary or when moving to step 2.

If the developer asks to preview an option in chat, send `{"kind":"preview","optionId":"bridge"}` with the requested option ID. This changes the diagram without answering, editing the plan, or advancing the revision.

Chat answers and corrections always take precedence over queued selections, even if the developer corrects Q1 while Q2 stays open. Discard the queued selection and immediately sync `{"question":null}`. Follow [step 1](../steps/01-decisions.md#before-asking-anything) to clear any prior approval and replace the Approved view before editing decisions. Record the chat changes, then sync the next eligible question, keeping its original number if still open. When either chat or Companion updates an earlier decision, apply [step 1's dependency re-check](../steps/01-decisions.md#changing-an-answer) before syncing the next eligible question.

Unless chat has superseded the answer, verify a `selection` event in Claude Code or OMP, a Wizard notification of a selection in Codex, or a developer request to check Companion in Codex or OMP. Take these steps in order, never in parallel:

1. Read `straddle-integration-plan.md`. Keep the entire `## Decisions` block exactly as read.
2. In OMP, run `straddle-wizard companion check <runId> <revision> --client omp --json`. Run `straddle-wizard companion check <runId> <revision> --client claude --json` in Claude Code, or `straddle-wizard companion check <runId> <revision> --client codex --json` outside the sandbox in Codex. Use the event or notification revision, or the latest saved revision for a manual check. Require exit 0 and `valid: true`. Match `revision`, `questionId`, `optionId`, and `optionLabel` against the current open question and, when verifying a `selection` event, the event. For a Codex notification or a manual check, use the selection from the check result.
3. Edit `straddle-integration-plan.md` only if chat hasn't superseded the answer. Match the entire previous `## Decisions` block as the old text, never just the open row. Record the verified choice as a developer answer with its reason. Preserve every other decision.
4. If the next open question is ready, save its open row and sync it using the checked revision. If you need to research it first, sync `{"question":null}` using the checked revision, then save the next open row and sync that question using the latest revision before you ask it or end the turn. Advance in chat without asking the settled question again.

On `valid: false`, a mismatch, or an edit conflict, discard the selection. Reread the plan and sync the current open question using the latest revision from Wizard. Never retry the stale edit. If a chat correction arrived, handle it first.

## Finish or disconnect

Connecting, previewing, and selecting never approve the plan, code edits, or Sandbox writes. Only the developer can approve the reviewed draft explicitly in chat. After [step 6](../steps/06-show-me.md) records `- Plan state: Approved` and the approval hash and refreshes `straddle-plan-visual.html`, sync `{"question":null}`. Wizard verifies the on-disk approval hash and displays **Approved**.

On `declined`, `disconnected`, or an unrecoverable command error, stop receiving and report the interruption. Keep all confirmed decisions in `straddle-integration-plan.md`. Resume the same open question in chat with its original number, or continue the current review. Don't reopen the pane automatically.

On a clean exit or `STRADDLE_ABORT`, sync `{"kind":"detach"}` if the run is still active.
