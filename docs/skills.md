# Choose a Straddle skill

Use Ask Straddle for a question about payments or the API. For work on an integration, start from your application directory so the agent reads the code and SDK you use.

[Install the skills or plugin](../README.md#install) before starting. The [v0.1.2 plugin release](https://github.com/straddle-build/skills/releases/tag/v0.1.2) includes nine skills. The default branch also includes [Ask Straddle](#ask-a-straddle-question), [Quickstart](#try-a-sandbox-payment), and [Payment Review](#review-changes-from-a-wizard-session).

## Choose a skill

Each skill has a defined task and an output you can inspect.

| Your task | Skill | Result |
| --- | --- | --- |
| Ask how a payment, webhook, or SDK works | [Ask Straddle](../skills/straddle-ask/SKILL.md) | An answer with sources, or a statement of what the agent couldn't verify |
| Try a Sandbox payment in an editable example app | [Quickstart](../skills/straddle-quickstart/SKILL.md) | Local source, a start command, and `straddle-quickstart.md` |
| Check your tools, SDK, environment, and MCP connections | [Setup](../skills/straddle-setup/SKILL.md) | `straddle-setup.md` with readiness and next actions |
| Choose products, integration model, SDK, and documentation | [Get Started](../skills/straddle-get-started/SKILL.md) | An orientation report and the next skill to run |
| Decide how Straddle fits your application | [Plan](../skills/straddle-plan/SKILL.md) | `straddle-integration-plan.md` with decisions, files, and tests |
| Implement an approved integration plan | [Integrate](../skills/straddle-integrate/SKILL.md) | Code changes and `straddle-integration-report.md` |
| Verify an integration or migration | [Test](../skills/straddle-test/SKILL.md) | `straddle-test-evidence.md` with results and gaps |
| Review production readiness | [Go Live](../skills/straddle-go-live/SKILL.md) | `straddle-go-live-report.md` with evidence and remaining work |
| Add Straddle beside an existing provider | [Migrate](../skills/straddle-migrate/SKILL.md) | A migration plan, approved code changes, and `straddle-migration-report.md` |
| Investigate a failure or review existing code | [Audit](../skills/straddle-audit/SKILL.md) | `straddle-audit-report.md` with confirmed findings and recovery steps |
| Consult shared rules while planning, building, or reviewing code | [Best Practices](../skills/straddle-best-practices/SKILL.md) | Product, SDK, account-scope, and notification guidance for integration work |

Setup records missing prerequisites. Get Started and Migrate require an API key and an explicitly selected Sandbox environment before they inspect the application. Set those values in your client environment as described in [Check your application](../README.md#check-your-application).

## Ask a Straddle question

Confirm that your agent lists `straddle-ask`. Ask "How do Straddle payment holds work?" or name the skill:

```text
Use the straddle-ask skill to explain the difference between failed and reversed charges.
```

Follow up in the same conversation with "What about payouts?" Wizard's built-in Ask uses public [Docs MCP](https://docs.straddle.com/developer-tools/mcp/docs-search) search and the excerpts it receives. In your existing agent, Ask can also search the bundled Ask and Best Practices references. Ask cites its sources and tells you what it couldn't verify if sources are missing or disagree.

Ask needs no project, Straddle API key, or API MCP connection. If a question needs account data or code changes, Ask suggests one next step without starting it. The skill doesn't change your agent's permissions.

## Try a Sandbox payment

Start with an empty folder and [configure Sandbox](../README.md#check-your-application) for the Straddle CLI and your app. Ask your agent to build an example in your own words:

```text
Use straddle-quickstart to build a checkout where customers pay my bike shop for a repair.
```

Open the local URL the agent gives you. You drive the checkout and approve each Sandbox write after you see the preview. The app shows what changed locally, what Straddle recorded, and what's still pending.

To try a change, ask Quickstart again in the same folder. It edits the existing source and updates `straddle-quickstart.md` with the start command and changes. The example isn't production-ready. To add payments to your own app, [plan an integration](#build-an-integration) in that project.

## Run a skill

In a Claude Code session with the Straddle plugin installed, invoke a skill by its plugin command:

```text
/straddle:straddle-plan
```

In Codex, Cursor, or a client with portable skills installed, name the skill and the work you want it to do:

```text
Use the straddle-plan skill to plan a Straddle integration in this repository.
```

To run the same stage through the Straddle Wizard, use its skill command:

```bash
npx @straddlecom/wizard@latest skill run straddle-plan
```

The agent reads the repository and asks for decisions it needs. Keep the resulting plan and reports in the application repository so later stages can use them.

## Build an integration

Use Setup to check prerequisites, then Plan to work through the payment and business decisions for your app, with HTTP POST webhooks as the default notification path (FIFO and polling endpoints under Advanced). Plan records the proposed files and tests for your review.

After approving the plan, ask Integrate to implement it:

```text
Use the straddle-integrate skill to implement the approved straddle-integration-plan.md.
```

Integrate changes only the files the plan names. It adds payment regression tests to your project and shows which break each test catches. You can rerun the command under `## Tests` in `straddle-integration-report.md` without Wizard, an agent, credentials, or live transactions.

Before creating Sandbox resources, Integrate shows the target, account, operation, payload summary, and idempotency key for approval. The report records both code changes and the requests that ran.

## Add Straddle beside another provider

Migrate inventories the existing provider and writes `straddle-migration-plan.md`. After you approve the plan, it adds Straddle code paths while keeping the existing provider path available.

Name your provider in the request:

```text
Use the straddle-migrate skill to plan adding Straddle beside our Stripe integration.
```

Provider guides cover CSG Forte (including iCG Pay / iCheckGateway and PaymentsGateway), Stripe, Plaid, Moov, Modern Treasury, Dwolla, Paya, Payliance, and other integrations. Customer-data transfer and production cutover need their own reviewed process. After the code changes, use Test with the approved migration plan.

## Verify an integration

Test reruns the plan's offline checks and exercises the approved payment flow through your running app. It matches the app's response to the delivered event and Straddle record in `straddle-test-evidence.md`. A skipped bank connection or missing required result leaves verification incomplete.

Name the plan to test, especially when the application has both kinds:

```text
Use the straddle-test skill to verify the approved straddle-integration-plan.md.
```

Sandbox writes receive their own preview and approval. If a check fails, use its evidence to direct the next Integrate change, then run Test again.

Go Live reviews configuration, code, Sandbox evidence, and operational setup. Its output supports your launch decision; you make the production change separately.

## Try a payment outcome

With an approved plan, ask Test to try one outcome now or in a later session. You don't need to repeat Plan or Integrate. For example:

```text
Try a Sandbox return after I ship the order.
```

Choose an [outcome](../skills/straddle-test/references/outcome-catalog.md) or describe it in your own words. Test explains what to expect, what you need and what will change. You approve each Sandbox write before it runs. Test adds the result to `straddle-test-experiments.md` without changing required verification or Wizard progress.

## Investigate existing code

Audit checks a reported symptom against the installed SDK and API contract, then reports confirmed findings with file locations and recovery steps.

Describe the behavior you observed:

```text
Use the straddle-audit skill to investigate duplicate payment updates in our webhook handler.
```

Review `straddle-audit-report.md` before approving a specific fix. Each approved fix becomes a separate recovery step.

## Review changes from a Wizard session

[Payment Review](../skills/straddle-payment-review/SKILL.md) checks the payment paths changed during a Wizard session and produces an advisory report. It uses `.straddle-wizard/session-baseline.json` to identify the session's changes, then checks authorization, ownership, server-side amounts, webhook verification, secret exposure, and recovery behavior.

Install it from the default branch with the skills installer or a repository marketplace. Confirm that `straddle-payment-review` appears in your client's skill list. To supply the required session baseline, use the compatible workflow from [Wizard source](https://github.com/straddle-build/wizard); the skill's [scope instructions](../skills/straddle-payment-review/steps/01-scope.md) describe that prerequisite.

## Find the shared references

Every skill uses [Best Practices](../skills/straddle-best-practices/SKILL.md) for the Straddle product model and integration rules. Its references cover credentials, account scope, payment behavior, notifications, and tool selection.

For installation and updates, return to the [repository README](../README.md). For authoring and evaluation checks, see [package validation](packaging.md#validation) and [evaluation evidence](eval-evidence.md).
