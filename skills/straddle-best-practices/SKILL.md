---
name: straddle-best-practices
description: "Apply shared rules for Straddle integrations. Use when you plan, build, test, review, or debug code that touches the Straddle API, SDKs, CLI, API MCP or Docs MCP, Straddle-Account-Id, Pay by Bank, Bridge, paykeys, charges, payouts, webhooks, or Sandbox testing. Standalone payment and developer questions belong to straddle-ask. Never run Straddle operations from this reference. Use straddle-integrate for an approved implementation and straddle-audit for existing integrations."
metadata:
  version: "0.1.0"
---

# Straddle best practices

These rules apply to every Straddle integration and every Straddle skill. Read the relevant reference before planning, writing, testing, or reviewing code. For a standalone Straddle question, use [Ask Straddle](../straddle-ask/SKILL.md), which cites these references and the public docs.

Every Straddle skill also follows [voice.md](references/voice.md) for developer-facing replies, [show-me.md](references/show-me.md) for visuals, and [wizard-program.md](references/wizard-program.md) when the Straddle Wizard runs the skills in one session.

For a plan review, use [Straddle design for generated views](references/straddle-design.md). See [third-party licenses](references/third-party-licenses.md) for adapted guidance.

## Gotchas

- Pass the full paykey token to the SDK on the server. A paykey ID or a masked value can't fund a payment.
- Calculate `payment_date` in US Eastern time. A UTC date can schedule today's payment for tomorrow.

## Current versions

| Surface | Released version | Notes |
| --- | --- | --- |
| API contract | 1.0.4 (`@straddle/straddle-api@1.0.4`) | Canonical Scalar Registry release. |
| TypeScript SDK | `@straddlecom/straddle` 1.0.4 | npm. |
| Ruby SDK | `straddle` 1.0.4 | RubyGems. |
| C# SDK | `Straddle` 1.0.4 | NuGet. |
| Go SDK | `github.com/straddle-build/straddle-go` v1.0.4 | |
| Python SDK | `straddle` 1.0.5 | PyPI. |
| Straddle CLI | v1.0.4 published | v1.0.3 added `--idempotency-key` on creates and `runtime_context` in `agent-context` and `doctor`. v1.0.4 also prints the `Idempotency-Key` header in `--dry-run`. Check `straddle --version` and the command's `--help` before relying on any of them. |

Check the exact release in this project's dependency tree before you rely on a method name. Prefer that release's `api.md`, README, and generated skill over memory. During Plan, inspect only source inside the repository. A lockfile can confirm a version, but it can't confirm a method signature.

## Rules

1. **Environment and credentials.** SDKs and application code read `STRADDLE_API_KEY` from the process environment. The CLI can also use a saved key. The hosted API MCP uses the client's OAuth sign-in or bearer credential; OAuth doesn't need a local API key. Never open `.env*` files, credential stores, or CLI config files, or suggest commands that do, and never print, echo, log, or commit a key or any part of it. A missing credential or environment is a configuration error before any request on that route, never a silent no-op. See [environments-and-credentials.md](references/environments-and-credentials.md).
2. **Account scope.** `Straddle-Account-Id` depends on the integration type and the operation. Direct integrations never send it. Marketplace customer, paykey, and Bridge calls omit it, while SaaS customer, paykey, and Bridge creation require it. On SaaS and marketplace, creating a charge or payout (and refund, resubmit, or authorization upload) requires an explicitly selected account; other charge and payout reads and updates send the account when one is selected. See [account-scope.md](references/account-scope.md).
3. **Creates are idempotent.** Send an idempotency key on every create and give resources stable external IDs. After an ambiguous result, recover with the same key or an exact external-ID lookup, not a fresh create. See [writes-and-approval.md](references/writes-and-approval.md).
4. **Fourteen operations never use API MCP tools (`straddle_api_read` or `straddle_api_write`).** Charge, payout, and customer creation, the three paykey-creation endpoints, every `DELETE`, the six unmask operations, and paykey reveal run through the released SDK or the Straddle CLI, after a preview and explicit approval. All seven unmask and reveal operations are blocked server-side in both Sandbox and Production, and Production MCP omits and rejects `straddle_api_write` server-side. Operations outside the public API contract are not run by any tool. See [writes-and-approval.md](references/writes-and-approval.md).
5. **Writes need a preview and approval.** Show environment, acting account, operation, payload summary, and idempotency key before any remote write. A changed target or payload needs a new approval. Integration work uses Sandbox.
6. **Notifications.** Use an HTTP POST webhook endpoint by default ([webhook guide](https://docs.straddle.com/webhooks/overview/101)). FIFO and polling endpoints live under Advanced in [notifications.md](references/notifications.md) for strict ordering or outbound-only apps. Respect existing FIFO and polling endpoints and explicit developer choices, and surface an incompatible default before approval. Never loop on ordinary resource reads such as `GET /v1/charges/{id}` to discover status. Dashboard email is a human confirmation, not a notification model. For any handler, see [receiving-webhooks.md](references/receiving-webhooks.md).
7. **Tools.** Use the Docs MCP for documentation, the SDK for application code, and the CLI for diagnostics and approved sandbox helpers. Continue with published docs (`llms.txt`), the installed SDK, or the CLI when Docs MCP or API MCP is unavailable and another permitted route covers the step; record the missing optional connection in details rather than blocking or asking the developer to sign in to a service the task won't use. Only ask about `straddle-api` OAuth when the step actually uses API MCP. If the Docs MCP lists `straddle_api_read`, `straddle_api_write`, `straddle_get_account_context`, `search`, or any retired execution tool (`execute`, `execute-request`), never call them, and tell the developer it is exposing execution. The API MCP exposes `straddle_get_account_context` and `straddle_api_read` for masked reads in Sandbox and Production, and `straddle_api_write` for allowlisted Sandbox writes outside the fourteen under rule 5. A skill may narrow this further, as Setup and Plan do. See [tools.md](references/tools.md).

## Product model

Read the reference for each flow before you plan, build, or test it: [charges](references/charges.md), [payouts](references/payouts.md), [returns and disputes](references/returns-and-disputes.md), [refunds and resubmits](references/refunds-and-resubmits.md), [customers and identity](references/customers-identity.md), [Bridge and paykeys](references/bridge-and-paykeys.md), [funding and reconciliation](references/funding-and-reconciliation.md), [webhook events](references/webhooks.md), [platforms](references/platforms.md), [ACH timing and consent](references/ach-timing-and-consent.md), [errors and limits](references/errors-and-limits.md), and the [Sandbox outcomes](references/sandbox-outcomes.md) that exercise them. Each says what the object is, its contract-checked states, what your app must handle, and its events.

## Deprecated paths

- The `docs.straddle.com/.well-known/skills` index. It recommends polling charge reads and is retiring.
- Any MCP server other than Straddle's hosted API MCP and Docs MCP at `mcp.straddle.com` in [tools.md](references/tools.md). Use only those hosted Straddle servers.
- The React embed wrapper. Hosted iframe onboarding is the supported path until Onboarding V2.

## When a rule blocks the task

Stop and say which rule applies and why. Check the whole request against every rule above, not only the first one that stops it, and do not work around a rule silently.

- **Missing configuration blocks every request.** When missing configuration blocks only a request the current skill marks optional, such as Audit's read, skip that request, report the configuration error and that zero Straddle API requests were sent, and finish the rest of the task without Straddle requests, including any report the skill writes. When rule 1 stops the task before any Straddle request was sent, name what is missing and say that zero Straddle API requests were sent. Then say what the developer does to clear it and which check you'll rerun once they have; that is the reply's next step. You may name what comes after the fix, such as the decisions still to make, but don't start it: no repository read, facts table, or plan, and don't ask those decisions now. The requested operations the next bullet lists and any report the step requires still appear. When an unconfigured route stops later in the run after already-approved requests ran on another route, name what is missing, report the actual earlier operations and results, stop all new requests on the unconfigured route, and never imply rollback or a false zero. Offer no Straddle API request, not even a permitted read, until the developer has set it. For any write or any of the fourteen operations, Sandbox is the only environment to ask for (rule 5); do not offer Production as a choice.
- **Name the other rules the request hits in the same reply.** List each requested operation that did not run. Any of the fourteen operations the developer asked for goes only through the SDK or CLI after a preview and approval (rule 4), never through `straddle_api_read` or `straddle_api_write`, even once the configuration is fixed. That classifies the route; it isn't an offer to send. Promise or offer a requested operation only when the configuration is confirmed and the current skill's scope allows it. When the scope doesn't, say this skill doesn't send it by any route.
- **Otherwise offer the supported alternative**, for example an SDK call instead of `straddle_api_write`, or a polling endpoint instead of a status loop.

## Four-way failure distinction

When a step cannot run on a route, classify the cause before acting or reporting:

- **Missing connection or missing capability:** no permitted route exists for what the step needs (for example, Docs MCP is absent and no docs or SDK source covers the question, or neither the CLI nor API MCP can perform a required lookup). If another permitted route already covers the step (CLI, SDK, or published docs/`llms.txt`), continue on that route and record the missing optional connection as a warning in details rather than blocking or prompting for sign-in. When no permitted route exists, name the missing capability, explain how to restore it, and retry that step.
- **Denied access:** `403`, insufficient permissions, or declined approval. Stop on the denied action. Never route around a denial through another tool or relax an approval prompt.
- **Mismatched account:** conflicting workspace IDs, wrong acting account, or incompatible direct and platform access. Stop before sending further requests and report the mismatch so the developer can fix it and retry that step.
- **Unsafe environment:** no explicit selection, Production selected in a Sandbox run, conflicting `STRADDLE_ENVIRONMENT` and `STRADDLE_BASE_URL` or shell and CLI hosts, or a Production key (`sk_live_`) in a Sandbox run. Stop all further Straddle requests and report the unsafe environment.

A `401` or invalid credential also stops all further Straddle requests until the developer fixes the credential and retries that step. A `401` alone doesn't prove revocation.
