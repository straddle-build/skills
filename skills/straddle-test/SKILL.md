---
name: straddle-test
description: "Verify a Straddle integration through the running app or try a Sandbox payment outcome. Use when a developer wants to test their integration or Sandbox setup, run the Straddle test matrix, check account scope or Straddle-Account-Id, prove paid, failed, returned (R01), or retried payments, explore a hold or dispute, confirm onboarding or notification delivery, or after straddle-integrate reports complete. Never change the integration. Preview each Sandbox write and get explicit approval."
metadata:
  version: "0.1.0"
---

# Straddle Test

Use one approved plan, either `straddle-integration-plan.md` from [straddle-plan](../straddle-plan/SKILL.md) and [straddle-integrate](../straddle-integrate/SKILL.md), or `straddle-migration-plan.md` from [straddle-migrate](../straddle-migrate/SKILL.md).

- **Required verification.** Run the plan's checks and record results and gaps in `straddle-test-evidence.md`.
- **Optional experiment.** Load the [outcome catalog](references/outcome-catalog.md) when the developer wants to try a payment outcome. Run only their chosen case. Write only `straddle-test-experiments.md`. Never modify `straddle-test-evidence.md` or change required verification status. Stop after the experiment, even in a Wizard session.

For both, read [running-app checks](references/running-app.md) when selecting the app entry point and before exercising the flow.

Read [straddle-best-practices](../straddle-best-practices/SKILL.md) first. Its rules apply to every step. Test uses the same preview, approval, and execution routes as [straddle-integrate](../straddle-integrate/SKILL.md), and cites them instead of restating them.

Write developer-facing replies in the [Straddle voice](../straddle-best-practices/references/voice.md); safety text and markers stay exact. In a [Straddle Wizard program](../straddle-best-practices/references/wizard-program.md) session, a finished handoff ends Test, not the turn: start the next listed skill as that page says.

## Boundaries

- **No architecture changes.** Test does not edit application code, configuration, or dependencies. Write only the report for this run. Only required verification may also record plan approval and refresh an existing plan view as step 1 directs. Report gaps to Integrate instead of fixing them.
- **Missing configuration stops every Straddle request.** Test establishes the environment and credentials with Integrate's offline checks, never `straddle doctor`. Without an accepted target (explicit Straddle Sandbox, or the offline synthetic localhost target under every condition below) and a credential for a route, Test runs only offline checks and discovery on that route, and records a configuration error for everything else.
- **Sandbox writes need an exact preview and explicit approval**, following Integrate's [preview step](../straddle-integrate/steps/04-preview.md). A denial or a changed context means zero writes. The fourteen excluded operations run only through the SDK or CLI.
- **Plan approval is not write approval.** An approved integration or migration plan authorizes the file changes it lists and names the verification to run. It authorizes no Straddle request. Every Sandbox write still needs its own exact preview and explicit yes in this run. A plan that is not approved under the rules in [step 1](steps/01-begin.md) blocks Test as if there were no plan.
- **Status arrives through the selected notification path.** Test observes transitions through the webhook, FIFO, or polling endpoint, waiting at most ten minutes. It never loops on charge, payout, account, or list reads. When asked to, it declines and names the endpoint it watches instead and the ten-minute wait. Dashboard email is a human confirmation only.
- **Sanitize evidence.** Keep secrets, tokens, bank details and personal data out of reports, replies and browser artifacts. Never offer to show unmasked data.
- **Evidence claims only what ran.** Discovery is reported separately from authenticated execution. The seven unmask and reveal operations are blocked server-side in both environments, and the remaining excluded create and delete operations stay SDK-only or CLI-only by workflow rule.
- **Offline synthetic target.** Test accepts the explicitly declared localhost target under the same conditions as Integrate ([offline-synthetic-target.md](../straddle-integrate/references/offline-synthetic-target.md)). Its evidence is labelled offline synthetic proof and never counts as live Straddle Sandbox proof.

## Gotchas

- A successful create doesn't prove the payment reached `paid`. Match the payment ID to a delivered event and the app's state.
- A synthetic webhook tests the receiver. Don't count it as evidence that Straddle processed a Sandbox payment.

## Steps

1. [steps/01-begin.md](steps/01-begin.md): confirm the plan, integration, and configuration, and select the scenarios.
2. [steps/02-offline.md](steps/02-offline.md): run the repository's tests and check the offline matrix.
3. [steps/03-preview.md](steps/03-preview.md): preview the Sandbox writes the scenarios need, and get approval.
4. [steps/04-sandbox.md](steps/04-sandbox.md): run the approved scenarios and observe notifications.
5. [steps/05-verify.md](steps/05-verify.md): run independent reads, keeping discovery and authenticated results separate.
6. [steps/06-evidence.md](steps/06-evidence.md): write the report for this run. Only required verification hands off to the next step.

Each step file lists what it needs, its allowed tools, the next step, and its summary and marker.

## Markers

Print each marker on its own line, exactly as shown, with one-line JSON. Open one step file at a time, in order, even when the request already answers the step's questions or the step needs no tools. Read the step file, then print its `STRADDLE_PROGRESS` marker immediately, before any other tool call, including reading a reference or the next step file. Do the step's work, and only then open the next step file. Do not read ahead, read several step files in one call or command, save markers up, or print them after the work or in the final report.

```text
STRADDLE_PROGRESS {"skill":"straddle-test","step":"01-begin"}
STRADDLE_ABORT {"skill":"straddle-test","step":"03-preview","reason":"configuration error: STRADDLE_API_KEY is not set"}
STRADDLE_HANDOFF {"skill":"straddle-test","status":"partial","report":"<summary>"}
```

For required verification, choose the handoff `status` as follows:

- `passed`: only when every required application flow ran through the running app and passed, every required API-level check (such as same-key retry replay or A/B account header checks) passed through the app's SDK or CLI path, and all required offline checks passed.
- `failed`: a required check ran and failed, including an app result that contradicts the plan.
- `partial`: no check failed, but a required result is missing. A skipped required bank connection, including the Bridge widget, or an app that won't start leaves the run `partial` or `failed`, never `passed`.
- `blocked`: no approved integration or migration plan, or no Straddle integration code, exists to test.

Only on a standard webhook endpoint, if both `paid` and `reversed` with `R01` arrived with the same `changed_at`, record ordering as `not verified`. That tie alone doesn't prevent a pass. Go Live lists ordering as a gap. An optional Payout transition that never arrives stays `not observed`.

Emit `STRADDLE_ABORT` when the run stops early. Still write the appropriate report. Emit `STRADDLE_HANDOFF` only for required verification.
