---
name: straddle-quickstart
description: "Build and run an editable local app that uses the real Straddle Sandbox. Use when a developer wants to try a payment, see a checkout or payout work, turn an idea into an example, or change an existing Quickstart. Let the developer drive the flow and approve each Sandbox write. Not for modifying their existing product, verifying an integration, or going live."
metadata:
  version: "0.1.0"
---

# Straddle Quickstart

Start with the developer's idea. Give them a running app, the source to change, and a way to see what happened to a payment. Quickstart works with or without Wizard.

## Boundaries

- Work only in the chosen example folder. Never change the starting project, Git history, branches, or Wizard files. Don't read agent transcripts or install hooks.
- Follow [Straddle Best Practices](../straddle-best-practices/SKILL.md) and write replies in the [Straddle voice](../straddle-best-practices/references/voice.md). Use Sandbox only. Keep credentials on the server and personal data out of the example, conversation, and report.
- The developer drives the flow. Preview every Sandbox write and get fresh explicit approval before sending it. Never open or drive a browser without permission.
- Label the example **Sandbox only. Not production-ready.** Stop after Quickstart. Never start Integration or claim this verifies the developer's app.

## Gotchas

- A saved CLI key doesn't mean the app has a key. Check the server process separately without printing the value.
- If the amount or merchant changes after a preview, discard the approval and show a new preview.
- A successful start means the app is running. It doesn't mean a payment ran or settled.

## Steps

Open one step at a time. Print its progress marker immediately after reading it, before any other tool call.

1. [Check the folder and Sandbox configuration](steps/01-begin.md).
2. [Shape one payment flow](steps/02-shape.md).
3. [Build the app](steps/03-build.md).
4. [Run it locally](steps/04-run.md).
5. [Hand it to the developer](steps/05-handoff.md) and stop.
6. [Change the existing example](steps/06-iterate.md) only on re-entry.

## Re-entry

Always run step 1. If `straddle-quickstart.md` exists, continue to step 6 instead of generating a new app. Preserve the developer's edits. An earlier run never approves a new request.

## References

- [Questions that change the example](references/questions.md) helps decide whether to ask anything.
- [App shape and approval checks](references/app-shape.md) describes the server, controls, and visible results.

## Markers

Print each marker on its own line with one-line JSON. Substitute the current step, status, and a short safe reason or summary. Don't put markers in files.

```text
STRADDLE_PROGRESS {"skill":"straddle-quickstart","step":"01-begin"}
STRADDLE_ABORT {"skill":"straddle-quickstart","step":"01-begin","reason":"the folder already contains another app"}
STRADDLE_HANDOFF {"skill":"straddle-quickstart","status":"ready","report":"straddle-quickstart.md"}
```

Use `ready` when the app is ready for the developer to try, `partial` when only part works, and `blocked` when they can't start. If the run stops early, print `STRADDLE_ABORT` and follow step 5's handoff rules. A question pauses the step without ending the run.
