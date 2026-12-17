---
name: straddle-payment-review
description: "Review the payment code a Straddle Wizard session changed. Use when Wizard launches a payment review after Test or a developer asks for a payment-path review of this session's changes. Check authorization, ownership, server-side amounts, webhook verification, secrets, CSRF, error recovery, Sandbox shortcuts, and refund guards. Report findings with severity and file locations in straddle-payment-review.md. Never edit code. Not for security certification or a full integration audit."
metadata:
  version: "0.1.0"
---

# Straddle Payment Review

Check the code this Straddle Wizard session changed in the repository in the current working directory against a fixed payment-path checklist, with fresh eyes, and report only the matches those changes caused. The agent that wrote the code is not the reviewer, so take nothing from earlier conversation. Read the code.

This review is advisory. It is not a security audit, penetration test, or certification, and a clean report does not mean the code is safe. Never call it a security review or imply assurance. It never blocks Go Live.

Read [straddle-best-practices](../straddle-best-practices/SKILL.md) first. Its rules on credentials, webhooks, and idempotency are the baseline.

## Boundaries

- **Wizard review.** When the request carries the line `Straddle Wizard review: print the report; don't write files.`, the Wizard has started this session as a separate, read-only process with no network. Write no file at all: step 3 prints the report and the Wizard saves it. Without that line, the only file you write is `straddle-payment-review.md` at the repository root.
- **Read-only.** Never edit, create, move, or delete any other file, even to fix a finding. Fixes go back through [straddle-integrate](../straddle-integrate/SKILL.md) after the developer approves them.
- **No mutation, no network.** In a Wizard review, the Wizard has already written the scope and hashes, so compute nothing. Read files with your read tools. Where a shell is your only way to read files (Codex, which the Wizard starts in its read-only sandbox), run only read-only commands that print files or search them, such as `cat`, `ls`, `rg`, `grep`, and `sed -n`, and never a Git command, package manager, build, test, or app code. Outside a Wizard review, run only this skill's `node scripts/session-state.mjs compare <snapshot>`, `git cat-file blob <snapshot>:<path>`, and the plan hash command. Never run `snapshot`, `git diff`, `git show`, `git status`, or `git hash-object`. They can write objects or run configured filter, textconv, or fsmonitor commands. No install, build, test run, app code, or anything that writes. No Straddle request, CLI call, MCP call, or web fetch.
- **Session scope.** Report a risk only when the session's changes caused it. Read unchanged auth, session, configuration, and caller code to judge the changed code, but a risk that lives entirely in unchanged code is not a finding, however bad it looks.
- **No secret values.** Never open `.env*`, private keys, or credential stores. Name a leaked key, signing secret, or paykey token by its file:line and kind, never by its value.

## Gotchas

- Outside a Wizard review, compare against the saved snapshot with the [Node.js script](scripts/session-state.mjs) or its [shell wrapper](scripts/session-state). A comparison against the last commit can include edits made before the session.
- If the baseline is missing, report `incomplete`. Taking a new snapshot now would hide the session's changes.

## Steps

1. [steps/01-scope.md](steps/01-scope.md): read the baseline and list the session's changes.
2. [steps/02-review.md](steps/02-review.md): apply the checks to those changes.
3. [steps/03-report.md](steps/03-report.md): print the report in a Wizard review, or write `straddle-payment-review.md`.

## Markers

Print each marker on its own line, exactly as shown, with one-line JSON. Open one step file at a time, in order. Read the step file, then print its `STRADDLE_PROGRESS` marker immediately, before any other tool call. Do the step's work, and only then open the next step file.

```text
STRADDLE_PROGRESS {"skill":"straddle-payment-review","step":"02-review"}
STRADDLE_HANDOFF {"skill":"straddle-payment-review","status":"findings","report":"straddle-payment-review.md: <one-paragraph summary>"}
```

`status` is the report's `Status` value: `clean`, `findings`, or `incomplete`.
