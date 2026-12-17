---
name: straddle-get-started
description: "Orient a developer who wants to add Straddle to an app. Use when they ask where to begin, which SDK, product, or integration model fits, or whether to try an editable Sandbox example before planning a full integration. Defaults payment updates to HTTP POST webhooks (with FIFO and polling endpoints under Advanced), and recommends documentation and the next skill. Changes nothing. Use straddle-quickstart to build the example."
metadata:
  version: "0.1.0"
---

# Straddle Get Started

Orient a developer in the repository in the current working directory: what the code already shows, which choices only they can make, which published SDK and documentation match those choices, and which Straddle skill to run next.

Read [straddle-best-practices](../straddle-best-practices/SKILL.md) first. Its rules on credentials, environments, account scope, tools, notifications, and missing configuration apply to every step and are not repeated here.

Write developer-facing replies in the [Straddle voice](../straddle-best-practices/references/voice.md); safety text and markers stay exact.

## Boundaries

- Read-only. Get Started writes no file, installs nothing, changes no client or MCP configuration, and sends no Straddle API request. Docs MCP search needs no credential and is allowed.
- Repository facts come from files you read. Product, integration model, and SDK come from the developer. Notification path defaults to an HTTP POST webhook endpoint unless existing repository receivers, an outbound-only constraint, or an explicit developer choice calls for FIFO or polling under Advanced. A framework or language narrows the SDK options; it never decides the product or integration model.
- Configuration first, offline. [Step 1](steps/01-begin.md) checks the key (`straddle auth status --agent`) and the environment before anything else, without `straddle doctor`, which sends a request. When either is missing, name it, ask the developer for it or point to [straddle-setup](../straddle-setup/SKILL.md), and stop. A question that needs an authenticated request (for example "which accounts do I have") goes to [straddle-setup](../straddle-setup/SKILL.md); never answer it with an empty or guessed result.
- SDK packages and versions come from the Current versions table in [straddle-best-practices](../straddle-best-practices/SKILL.md).

## Gotchas

- A seller table doesn't tell you who owns the customer relationship. Ask before recommending account headers.
- If the developer only wants to try a payment, recommend [Quickstart](../straddle-quickstart/SKILL.md). Don't create a folder or start the example yourself.

## Steps

For an editable Sandbox example, run step 1's offline check, then go straight to [step 4](steps/04-route.md) for the short handoff. Skip the repository survey and integration choices. For integration advice, run all five steps in order.

1. [steps/01-begin.md](steps/01-begin.md): check the key and environment offline, then record what the developer already decided.
2. [steps/02-repository.md](steps/02-repository.md): gather repository facts with file evidence.
3. [steps/03-choices.md](steps/03-choices.md): ask the choices the repository cannot answer.
4. [steps/04-route.md](steps/04-route.md): map the choices to SDK, documentation, and the next skill using [references/routing.md](references/routing.md).
5. [steps/05-report.md](steps/05-report.md): give the orientation report in chat and print the handoff marker.

## Markers

Print each marker on its own line, exactly as shown, with one-line JSON. Open one step file at a time in the order for the selected route. Read the step file, then print its `STRADDLE_PROGRESS` marker immediately, before any other tool call, including reading a reference or the next step file. Do the step's work before opening the next step file.

```text
STRADDLE_PROGRESS {"skill":"straddle-get-started","step":"02-repository"}
STRADDLE_ABORT {"skill":"straddle-get-started","step":"03-choices","reason":"developer stopped orientation"}
STRADDLE_HANDOFF {"skill":"straddle-get-started","status":"routed","report":"<one-paragraph summary>"}
```

Use `routed` for the Quickstart handoff or when every integration choice is answered and a next skill is named. Use `needs_input` when an integration choice is still open or `blocked` when a prerequisite stops routing. Emit `STRADDLE_ABORT` only when the developer stops the run.
