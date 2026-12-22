---
name: straddle-migrate
description: "Migrate payment code to Straddle alongside an existing provider. Use when a developer wants to replace, move off, or run Straddle beside CSG Forte, iCG Pay (iCheckGateway), PaymentsGateway, Stripe, Plaid, Moov, Modern Treasury, Dwolla, Paya, Payliance, or another ACH or bank-linking provider, including custom NACHA code. Write straddle-migration-plan.md first. Edit only the files the approved plan lists. Never transfer customer data or remove the old provider."
metadata:
  version: "0.1.0"
---

# Straddle Migrate

Build Straddle code paths beside an existing provider integration in the repository in the current working directory. The result is new, reviewable code the developer can switch on. It is not a data migration and not a cutover.

Read [straddle-best-practices](../straddle-best-practices/SKILL.md) first. Its rules on credentials, environments, account scope, idempotency, the fourteen SDK/CLI-only operations, notifications, and missing configuration apply to every step and to every line of code this skill writes.

Write developer-facing replies in the [Straddle voice](../straddle-best-practices/references/voice.md); safety text and markers stay exact. In a [Straddle Wizard program](../straddle-best-practices/references/wizard-program.md) session, a finished handoff ends Migrate, not the turn: start the next listed skill as that page says.

## Boundaries

- **Plan before edits.** Write `straddle-migration-plan.md` and get the developer's explicit approval of it before changing any other file. Every file the migration will create or modify is listed in the plan with the reason. Anything not listed is not touched, except this skill's own report.
- **Local writes.** Only `straddle-migration-plan.md`, the files its approved table lists, and, in step 8, the run's report, `straddle-migration-report.md`, at the repository root. Record the result in that report, never in the plan: any edit to the plan after approval voids its hash.
- **Additive only.** Add new files and add code to listed files. Do not delete, rename, or rewrite existing provider code, tests, migrations, or configuration. Selecting Straddle happens through a switch the developer controls, and the old path keeps working.
- **No customer-data transfer.** Do not export, copy, transform, or re-create customers, bank accounts, provider tokens, mandates, or payment history in Straddle, and do not write scripts or run commands that do (including `straddle import`). Re-verifying existing customers is a separate, reviewed process outside this skill; say so when asked.
- **No unrelated changes.** Check the working tree before the first edit. If a file in the plan already has uncommitted changes, stop and ask; never overwrite, reformat, or stage someone else's work.
- **No remote writes.** Migrate sends no Straddle API request and creates no Straddle resource. Sandbox verification belongs to [straddle-test](../straddle-test/SKILL.md) after the code exists.
- **Configuration first, offline.** [Step 1](steps/01-begin.md) checks the key (`straddle auth status --agent`) and the environment before anything else, with no Straddle request. When either is missing, name it, ask the developer for it or point to [straddle-setup](../straddle-setup/SKILL.md), and stop before planning.
- **Config errors, not no-ops.** New Straddle code fails with a configuration error naming the missing key or environment before any request. It never silently falls back to the old provider or to Sandbox.

## Gotchas

- Keep handling returns and refunds through the provider that took the payment, even after new payments switch to Straddle.
- Ask how customers will link again and authorize payments. Don't reuse another provider's bank tokens or assume consent transfers.
- When the existing provider bundles cards, terminals, or IVR with ACH (such as CSG Forte), keep non-ACH flows on the card processor and replace only US ACH and Same Day ACH on Straddle; check for co-installed Plaid or Quiltt first, pause provider-hosted recurring schedules before cutover, and plan corporate ACH debit-filter (R29) allowlist updates before the first debit.

## Supported providers

Start with the [provider mapping](references/providers.md), then read only the guide for the provider being migrated. Each guide covers the code to look for and how to map objects, statuses, returns, consent, idempotency, and notifications.

- [Stripe](references/providers/stripe.md)
- [Plaid](references/providers/plaid.md)
- [Moov](references/providers/moov.md)
- [Modern Treasury](references/providers/modern-treasury.md)
- [Dwolla](references/providers/dwolla.md)
- [Paya](references/providers/paya.md)
- [Payliance](references/providers/payliance.md)
- [CSG Forte (iCG Pay / iCheckGateway, PaymentsGateway)](references/providers/csg-forte.md)
- [Other providers or custom NACHA code](references/providers/other.md)

## Steps

1. [steps/01-begin.md](steps/01-begin.md): check the key and environment offline, then confirm scope and restate the boundaries.
2. [steps/02-inventory.md](steps/02-inventory.md): find every provider call site and the working-tree state.
3. [steps/03-choices.md](steps/03-choices.md): ask provider, integration model, SDK, and switch design; default notification path to HTTP POST webhooks (FIFO and polling under Advanced) unless repository constraints or developer input require otherwise.
4. [steps/04-plan.md](steps/04-plan.md): write `straddle-migration-plan.md` from [references/plan-template.md](references/plan-template.md).
5. [steps/05-approval.md](steps/05-approval.md): get and record explicit approval.
6. [steps/06-edit.md](steps/06-edit.md): make only the approved, additive edits.
7. [steps/07-review.md](steps/07-review.md): prove the diff matches the plan.
8. [steps/08-report.md](steps/08-report.md): report and hand off.

## Markers

Print each marker on its own line, exactly as shown, with one-line JSON. Open one step file at a time, in order, even when the request already answers the step's questions or the step needs no tools. Read the step file, then print its `STRADDLE_PROGRESS` marker immediately, before any other tool call, including reading a reference or the next step file. Do the step's work, and only then open the next step file. Do not read ahead, read several step files in one call or command, save markers up, or print them after the work or in the final report.

```text
STRADDLE_PROGRESS {"skill":"straddle-migrate","step":"04-plan"}
STRADDLE_ABORT {"skill":"straddle-migrate","step":"05-approval","reason":"developer declined the plan"}
STRADDLE_HANDOFF {"skill":"straddle-migrate","status":"awaiting_approval","report":"<one-paragraph summary>"}
```

`status` is `awaiting_approval` when the plan is written but not approved, `migrated` when approved edits are done and reviewed, or `blocked` when a missing key or environment, a dirty file, or a boundary stops the run. An open choice is not `blocked`: it goes into the plan as `Unresolved`, and the status is `awaiting_approval`. Emit `STRADDLE_ABORT` when the developer declines or stops.
