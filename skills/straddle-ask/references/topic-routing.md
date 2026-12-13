# Find the passage that answers the question

Use the relevant section only. Check the cited source for the developer's case before answering.
These prompts guide retrieval. They don't replace the sources.

## Holds and payment statuses

Search for "who can release a hold, Watchtower, pending". In [Payment statuses](https://docs.straddle.com/guides/payments/statuses), check "Complete status reference" and "Hold states". Use [Charges](../../straddle-best-practices/references/charges.md) and [Payouts](../../straddle-best-practices/references/payouts.md) for operation windows.

- A hold pauses a payment before network submission. You can place one while the payment is `created` or `scheduled`. For `on_hold`, check `status_details.source`.
- With `user_action`, the developer can release or cancel their own hold. With `watchtower`, for example `risk_review` or `amount_too_large`, Straddle must review and authorize release. A Sandbox release of an `amount_too_large` hold is an observation. Don't build on it.
- At `pending`, Straddle has sent the payment to the network. You can't hold, release, or cancel it. Those requests return `422`.
- For charges, the operations are `holdCharge`, `releaseCharge`, and `cancelCharge`. For a payout follow-up, apply the same windows and release rules to `holdPayout`, `releasePayout`, and `cancelPayout`. Name `payout.event.v1` and include the payout return exception below.

## Failed and reversed payments

Search for "receiving bank returns a paid payout effective date". Cite "Understanding failed vs reversed" in the payment status guide for the distinction:

- A charge is `failed` if declined or returned before funding completes. A charge returned after funding is `reversed`. The funds were deposited and then withdrawn. A `paid` charge isn't final.
- A payout the receiving bank returns moves to `failed`, not `reversed`, even after `paid`. For payouts, `paid` means the effective date arrived. It doesn't confirm the receiving bank accepted the funds.

Use the guide's explicit payout exception for that transition. Don't infer it from the shared status list or apply general charge return guidance to payouts. For ACH codes and disputes, check [Returns and disputes](../../straddle-best-practices/references/returns-and-disputes.md).

## Webhooks and repeated statuses

Search for "webhook event catalog" and compare [Webhook events](../../straddle-best-practices/references/webhooks.md) with the [Webhook event catalog](https://docs.straddle.com/webhooks/overview/events). A single payload schema doesn't list all the families.

- Cover `charge`, `payout`, `customer`, `paykey`, and `funding_event`. Only platforms use `account`, `representative`, `linked_bank_account`, and `capability_request`.
- `.created.v1` fires once on creation. `.event.v1` fires on creation and every later change. Both can report the same creation.
- For repeated statuses, search for "funding_ids same status". The catalog's "Payments" section explains that linking a payment to funding changes `funding_ids`. Straddle sends another `charge.event.v1` or `payout.event.v1` with a new `event_id` and possibly the same `status`. Distinguish this from redelivery of one event. Sandbox charges have also shown repeated `pending` entries in `status_history`.
- Follow [Ordering status changes](../../straddle-best-practices/references/receiving-webhooks.md#ordering-status-changes). Deduplicate by `event_id`. Record new funding links without repeating side effects for the same payment status. Order status changes by `status_details.changed_at`, falling back to `updated_at`, not arrival order.

## SDK examples

Match the requested language and release. If no version was given, use [Current versions](../../straddle-best-practices/SKILL.md#current-versions) or a documented release. Name the version. Check its SDK reference for the exact method and arguments and the operation schema for fields and requirements. An API operation ID isn't an SDK method.

Give a short example in the requested language with synthetic values. Never run it. If you can't verify the signature, say so instead of inventing code. For a question about an installed version, use its `api.md` or README only if already supplied in an authorized project context. Don't open the project to find it.

## Other questions

Choose the reference by what the developer needs to decide.

| Question | Best Practices or public guide | What to check |
| --- | --- | --- |
| Webhook, FIFO, or polling endpoint? | [Notifications](../../straddle-best-practices/references/notifications.md) | Delivery order, batching, and consumer offsets. Never poll ordinary resources for changes. |
| Which account acts? | [Account scope](../../straddle-best-practices/references/account-scope.md) | Direct, SaaS, or marketplace, then the operation's `Straddle-Account-Id` rule. |
| Why did a request fail? | [Errors and limits](../../straddle-best-practices/references/errors-and-limits.md) | The operation, status code, error type, and safe retry conditions. |
| Can I retry or refund? | [Refunds and resubmits](../../straddle-best-practices/references/refunds-and-resubmits.md) | Original payment state and eligibility. |
| When does money move? | [ACH timing and consent](../../straddle-best-practices/references/ach-timing-and-consent.md) and [Funding and reconciliation](../../straddle-best-practices/references/funding-and-reconciliation.md) | Payment date, network submission, and funding are distinct. |
| How do I link a bank account? | [Bridge and paykeys](../../straddle-best-practices/references/bridge-and-paykeys.md) | Link method, verification, and paykey status. |
| Which investigation fits? | [Payment operations playbooks](https://docs.straddle.com/playbooks/overview) | Name the matching guide and what it checks. Don't start it. |
