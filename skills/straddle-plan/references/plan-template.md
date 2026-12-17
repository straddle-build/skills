# Straddle integration plan

## Status

- Plan state: Draft | Approved | Blocked
- Approval: none | date, "the developer's words", recorded by straddle-plan, straddle-integrate, or straddle-test, sha256 (see Integrate step 1, Recorded approval)
- Plan origin: greenfield | adopted (optional; set `adopted` when drafting a baseline from an existing Straddle integration)
- Last reviewed:
- Repository and branch:
- Straddle skills version:
- API contract version: 1.0.4, or the version the installed SDK targets
- SDK package and version (installed, pinned but unverified, or release to add):

## Goal

The business outcome, who uses it, and the Straddle products in scope.

## Decisions

Plan step 1 logs one question at a time. Number new questions across turns, starting at `Q1` and continuing from the highest number in this table. Resume at the next `open` decision with its original number. Leave the number blank for decisions the repository, Setup, or developer settled before you asked.

- Source: `developer`, `developer, accepted recommendation`, `assumption (default)` (supported engineering default in greenfield planning, reviewed with the plan), `assumption` (the developer didn't know or unverified in baseline adoption), `inferred from <file:line>` (observed in an existing Straddle codebase during baseline adoption, awaiting developer confirmation; update to `developer` or `developer (confirmed from <file:line>)` once confirmed), `Setup`, the repository `file:line`, or the Straddle reference for a product rule.
- Answer: the decision, `open` while waiting for an answer or reference, or `Unresolved` when the developer left it undecided.
- Why: the reason for the choice or the name of the unreadable reference blocking it.

Replace the examples with the actual decisions. Don't prefill unanswered choices.

| # | Decision | Answer | Source | Why |
| --- | --- | --- | --- | --- |
| | Integration type | direct (`account`) / SaaS / marketplace | | |
| | Products | charges / payouts / both | | |
| | Bank connection | one or more of Bridge widget / Plaid / Quiltt / bank details, primary first; the Bank connection methods table has a row for each | | |
| | Your identifiers | `external_id` and `metadata` keys per create | | |
| | Read strategy | local projection from events, cache cleared by events and review decisions, safety TTL | | |
| | SDK | TypeScript / Python / Ruby / C# / Go | | |
| | Notification path | webhook endpoint (default) / FIFO endpoint (Advanced) / polling endpoint (Advanced) | | |
| | Customer-facing onboarding (platforms) | hosted iframe | | |
| | Other applicable decisions, such as review, returns after `paid`, refunds and resubmits, identity mapping, duplicate events, and reconciliation | | | |

## Glossary

Terms the interview settled, in Straddle's meaning where Straddle has one, with no implementation detail.

- **Term**: what it is, in one or two sentences. _Avoid_: other words for it.

## Repository evidence

- Language, framework, package manager:
- Test command:
- Existing payment or bank-linking providers to keep:
- Entry points where Straddle calls belong:
- Existing tests to extend:

## Bank connection methods

One row per method the Bank connection decision chose, in its order: 1 is the primary, each later number a fallback. Delete the rows it didn't choose. Integrate wires every row, and Test runs a Sandbox paykey for each.

| Order | Method | When the app uses it | Create operation | Paykey token |
| --- | --- | --- | --- | --- |
| | Bridge widget | | `createBridgeToken`, then the customer completes the widget in the browser | the full token the app receives for the widget's paykey, stored encrypted; `revealPaykey` only to recover one the app didn't keep. A masked `paykey` from a list or get never goes into a payment |
| | Bank account details | | `createBankAccountPaykey` | `data.paykey` from the create, stored encrypted; `revealPaykey` only to recover one the app didn't keep |
| | Plaid processor token | | `createPlaidPaykey` | `data.paykey` from the create, stored encrypted; `revealPaykey` only to recover one the app didn't keep |
| | Quiltt token | | `createQuilttPaykey` | `data.paykey` from the create, stored encrypted |

## Identifiers and reads

| Create | `external_id` | `metadata` keys |
| --- | --- | --- |
| `createCustomer` | | |
| `createBridgeToken` | | none: the create doesn't accept `metadata` |
| paykey create, per method | | |
| `createCharge` | | |
| `createPayout` | | |

- Read strategy, from the Decisions log: which views read the local projection, which events and review decisions clear the cache, and the safety TTL.
- Logs or activity view: the stored IDs each trace joins, following [The object chain](../../straddle-best-practices/references/bridge-and-paykeys.md#the-object-chain).

## Application flow

Number each operation. Cite the project file that confirms its SDK method. Without local SDK source, use the API operation ID and `SDK method: verify after install` here and in the Sandbox tables. Remove steps that do not apply.

1. Create or reuse the customer by external ID.
2. Connect a bank account through the method the Bank connection methods table gives for this customer. A paykey create returns the paykey `id` and the full token in `paykey`. For the Bridge widget, `createBridgeToken` returns only a `bridge_token` for the widget, and the paykey comes from the customer completing the widget. Store the token encrypted, and never record it in this plan.
3. Create the charge or payout with that token in `paykey`, plus consent, payment date, external ID, and idempotency key.
4. Receive status changes through the chosen notification path.
5. Reconcile from delivered events.

## Account scope

| Operation | Header for this integration type | Source |
| --- | --- | --- |
| | sent / required / omitted | best-practices account-scope reference |

- How the application selects the acting account:
- How it switches between accounts:
- Missing required account: fails locally with a configuration error and zero requests, proved by:

## Two-account proof (SaaS and marketplace)

- Sandbox account A (external ID):
- Sandbox account B (external ID):
- Charge or payout for each, with the evidence that proves the account on each result:
- Header-omitted operations verified omitted:

## Onboarding (SaaS and marketplace)

- Sandbox testing: accounts created through the API after preview and approval.
- Customer-facing: hosted iframe with `env=sandbox` and a required `externalId`; account resolved through the notification path or an exact external-ID lookup.

## Notifications

- Endpoint type and events subscribed (default: HTTP POST webhook endpoint, guide: `https://docs.straddle.com/webhooks/overview/101`; FIFO and polling endpoints under Advanced):
- Signature verification helper and raw-body access (FIFO: `svix-*` headers):
- FIFO body shape, from a captured delivery or the dashboard's transformation test output:
- Duplicate handling (event ID storage):
- Acknowledgement: `2xx` after one event is stored (webhook), after the whole batch commits (FIFO), or the polling consumer ID, offset storage, and commit:
- Status transitions to record, including `paid` then `reversed` with `R01`, ordered by `changed_at` with delivery order breaking a tie (best-practices receiving-webhooks reference, Ordering status changes):

## Lifecycle handling

What the app does for each status its notification path delivers, from the Decisions log and the "What your app must handle" section of the named best-practices reference. Keep the rows for the resources in scope.

| Resource | Status or event | What the app does | Decision | Reference |
| --- | --- | --- | --- | --- |
| Customer | `review`, `rejected` | | | `customers-identity.md` |
| Paykey | `review`, `rejected`, `blocked` (R29) and the one-time unblock, `inactive` | | | `bridge-and-paykeys.md` |
| Charge | `paid` | | | `charges.md` |
| Charge | `failed`, and `reversed` after `paid` (R01, disputes) | | | `returns-and-disputes.md` |
| Charge | `on_hold`, `cancelled` | | | `charges.md` |
| Refund and resubmit | `refundCharge` payout, `resubmitCharge` | | | `refunds-and-resubmits.md` |
| Payout | `paid`, `failed`, `reversed` | | | `payouts.md` |
| Funding event | `charge_deposit`, `charge_reversal`, `payout_withdrawal`, `payout_return` | | | `funding-and-reconciliation.md` |
| Account (platforms) | `onboarding`, `active`, `rejected` | | | `platforms.md` |

## Configuration

- `STRADDLE_API_KEY` read from the process environment; a missing key or environment raises a configuration error before any request.
- Environment: Sandbox (`https://sandbox.straddle.com`).

## File changes

| File | Existing or new | Change | Behavior proved | Test |
| --- | --- | --- | --- | --- |
| | | | | |

## Future Sandbox writes

Each row runs later, in Integrate or Test, only after its own preview and approval. Charge rows here are Integrate's. Test reuses the accounts, customers, and paykeys these rows create, by exact external ID, but makes its own charges with fresh external IDs and keys for every run, as Test's [preview step](../../straddle-test/steps/03-preview.md) says. A charge or payout row takes the full token from the paykey create row's `data.paykey`. Add a `revealPaykey` or `getUnmaskedPaykey` row only for an existing paykey whose token the app didn't keep. It is one of the fourteen, so it names the SDK or CLI.

| Order | Operation | Executing tool | Account | External ID | Idempotency key source |
| --- | --- | --- | --- | --- | --- |
| | | Verified SDK method / `SDK method: verify after install` with API operation ID / CLI command / permitted MCP operation | | | |

## Verification

- Repository tests and the test command:
- Retry with the same idempotency key:
- Two-account proof (SaaS and marketplace):
- Notification proof (one signed event received, duplicate ignored):
- Payout handlers, refund payouts included (`paid`, `failed`, `reversed`): offline, fed recorded `payout.event.v1` payloads. A live Sandbox payout scenario is optional, needs the developer's approval, and records any transition it doesn't reach as `not observed`.

Sandbox scenarios: the rows of the scenario matrix in the best-practices `sandbox-outcomes.md` (What your app must handle) for each lifecycle this plan covers.

| Scenario | Create with | Must observe through the notification path | Proves |
| --- | --- | --- | --- |
| Happy path | customer `verified`, paykey `active`, charge `paid` | `paid` | Fulfillment |
| Return after paid | charge `reversed_insufficient_funds`, with Test's timed funding sweep row | `paid`, then `reversed` with R01 | Clawback after fulfillment |

## Payment regression tests

Write the command and one browser suite choice as a list:

```markdown
- Regression command: <standalone command without Wizard or an agent>
- Browser suite: existing <tool> | new, approved (<tool>) | open (waiting for developer permission) | not added (developer declined) | not applicable (no browser payment path)
```

| Behavior to protect | Test file | Kind (unit, handler, browser) | Break to demonstrate |
| --- | --- | --- | --- |
| | | | |

## Unresolved decisions

- None yet. Each open item (including open questions or unverified assumptions from baseline adoption) names Plan's recommended answer and whether it blocks implementation.

## Approval boundaries

- Approving this plan permits only the file changes listed above.
- Existing provider code stays unless a separate migration plan authorizes it.
- Every Sandbox write needs its own preview and approval at the time it runs.
- The fourteen excluded operations run only through the SDK or the Straddle CLI.
