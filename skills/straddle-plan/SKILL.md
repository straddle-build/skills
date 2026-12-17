---
name: straddle-plan
description: Write or refresh a source-backed straddle-integration-plan.md before any Straddle code change or Sandbox resource creation. Use when a developer wants to plan, scope, or design a Straddle integration (Pay by Bank, charges, payouts, Bridge, paykeys, direct, SaaS, or marketplace platforms), asks which SDK, headers, notification path, or tests they need, or after straddle-setup reports ready. Use it to review the plan visually in straddle-plan-visual.html before approval, record explicit plan approval, revise or correct a plan, or check an existing plan's approval status. Plan interviews the developer one payment or business decision at a time, records supported engineering defaults for review, and only describes future writes.
metadata:
  version: "0.1.0"
---

# Straddle Plan

Write or revise `straddle-integration-plan.md` in the application repository, asking one question at a time. The plan names the files, SDK methods, account rules, notification path, tests, and every future Sandbox write before anyone changes code. Show `straddle-plan-visual.html` for review before approval. Record explicit approval of the Markdown plan, check an existing approval, or clear it when the developer requests a correction.

Read [straddle-best-practices](../straddle-best-practices/SKILL.md) first. Its rules on credentials, account scope, idempotency, the fourteen excluded operations, notifications, and tools apply to the plan and are cited there rather than copied.

Write developer-facing replies in the [Straddle voice](../straddle-best-practices/references/voice.md); safety text and markers stay exact. In a [Straddle Wizard program](../straddle-best-practices/references/wizard-program.md) session, Plan finishes when step 6 records the approval. That ends Plan, not the turn: start the next listed skill as that page says.

## Boundaries

- Plan writes only `straddle-integration-plan.md` and its self-contained view, `straddle-plan-visual.html`, at the repository root. Save both before asking for approval, with or without Wizard. Never open a browser or another app without explicit developer permission. Plan never edits application code, installs packages, or changes configuration.
- Read any existing plan first. If `Plan origin: adopted` and any Decisions row has source `inferred from <file:line>` or `assumption`, treat even an `Approved` plan as unapproved. Return to [step 1](steps/01-decisions.md) before checking the hash or continuing a Wizard program.
- For an `Approved` plan with no requested changes, check [Recorded approval](../straddle-integrate/steps/01-begin.md#recorded-approval) with only its hash command. If the plan is unblocked and the hash matches, skip the interview. Restore a missing or stale Approved view with [show-me.md](../straddle-best-practices/references/show-me.md#html-structure). Confirm the approval without asking again or rewriting it. Direct Plan stops. A Wizard program continues only to its next eligible listed skill.
- A correction or invalid approval voids the old approval immediately. Before revising the plan or asking a question, clear the recorded approval and replace any Approved view as [step 1](steps/01-decisions.md#before-asking-anything) directs. Repeat steps 3 to 5 after settling changes. Opening the view or confirming interview answers authorizes nothing.
- No remote writes. Plan never creates, deletes, unmasks, or reveals anything through the API. It never runs a bootstrap.
- Use the agent's existing permissions to list, search, or read relevant files in this repository and the bundled Straddle skills. Prefer file tools. For a shell lookup, run one read-only command with explicit paths, such as `cat package.json` or `ls src`. Don't chain commands, change directories, use loops, expand wildcards, pipe or redirect output. Don't follow links outside those locations or inspect unrelated files, hidden logs, or tool diagnostics.
- Keep lookups read-only. Don't execute project code, inspect Git, or probe the machine for tools. Other commands are limited to the optional CLI help in [step 2](steps/02-sources.md), the [approval hash](../straddle-integrate/steps/01-begin.md#recorded-approval), and Companion when requested. Take the branch and date from session context or mark them unknown in a draft. If the approval date is missing, ask the developer before recording approval.
- Plan finds the facts in the repository, the installed SDK, and the references before asking for decisions. It doesn't pick the integration type or SDK for the developer. It records supported engineering defaults, such as HTTP POST webhooks, as recommendations for the developer to review or override, and respects existing repository endpoints and explicit choices.
- Never launch Wizard automatically or start a second agent. Only when the developer explicitly asks for Wizard Companion in Claude Code, Codex, or OMP, follow [references/companion.md](references/companion.md) and disclose what the panes share before opening one. When invoked directly, stop after approval unless the developer asks to continue.
- Do not read `.env*`, credential stores, or private keys.

## Gotchas

- A developer who confirms the interview answers hasn't approved the plan. Ask them to review the saved Markdown and its visual before approval.
- If the plan changes, clear the approval and refresh the visual. An old hash can't authorize edits or Sandbox writes.

## Steps

1. [steps/01-decisions.md](steps/01-decisions.md): interview the developer one decision per turn. Follow [references/interview.md](references/interview.md) (adapted from mattpocock/skills, MIT; notice in [references/third-party-licenses.md](references/third-party-licenses.md)). Record each decision and settled term in the plan. In adopt mode, inspect the existing Straddle codebase first to draft inferred choices, assumptions, and open questions.
2. [steps/02-sources.md](steps/02-sources.md): check the project dependencies, local SDK source if available, and current Straddle docs.
3. [steps/03-write-plan.md](steps/03-write-plan.md): write the plan from [references/plan-template.md](references/plan-template.md).
4. [steps/04-review.md](steps/04-review.md): check the plan file against the rules and fix it.
5. [steps/05-handoff.md](steps/05-handoff.md): save the Draft visual before approval, give its local path, and summarize what changes and what needs a decision inline. Print the handoff and wait for review.
6. [steps/06-show-me.md](steps/06-show-me.md): only after a `draft` handoff and explicit developer approval of the current, unblocked Markdown plan, record its approval hash and refresh `straddle-plan-visual.html` to Approved. Each Sandbox write still needs its own preview and approval.

Each step lists its sources, permitted actions, next step, summary, and marker.

## Markers

Print each marker on its own line, exactly as shown, with one-line JSON. Open one step file at a time, in order, even when the request already answers the step's questions or the step needs no tools. Right after reading a step file, and before any other tool call (including reading a reference or the next step file), send a visible progress message whose first line is that step's `STRADDLE_PROGRESS` marker, printed once. When the step's work needs no tools, such as a review or a summary of output already in the conversation, make the one sentence after the marker that step's result before you open the next step file. Do the step's work, and only then open the next step file. Do not read ahead, read several step files in one call or command, save markers up, or print them after the work or in the final report.

```text
STRADDLE_PROGRESS {"skill":"straddle-plan","step":"01-decisions"}
STRADDLE_ABORT {"skill":"straddle-plan","step":"01-decisions","reason":"developer did not choose an integration type"}
STRADDLE_HANDOFF {"skill":"straddle-plan","status":"draft","report":"<summary>"}
```

`status` is `draft` when the plan is complete and awaits the developer's approval, or `blocked` when unresolved decisions stop implementation.

Each step 1 question ends the turn without a `STRADDLE_HANDOFF`. Resume step 1 when the developer answers.

Outside a Wizard program, `STRADDLE_HANDOFF` ends the planning turn. In a Wizard program it also stops for the developer's review, because the plan isn't approved yet. Step 6 continues on a later turn, only when the handoff was `draft` and the developer then explicitly approves the plan. It prints its own `STRADDLE_PROGRESS` marker and no second handoff.
