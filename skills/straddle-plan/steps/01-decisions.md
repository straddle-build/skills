# Step 1: Decisions

- **Needs:** the developer's request, the Setup report (`straddle-setup.md`) when one exists, and `straddle-integration-plan.md` when one exists.
- **Tools:** Locate and read relevant project files and bundled references yourself. Don't start a subagent. Write and Edit only `straddle-integration-plan.md` and `straddle-plan-visual.html`. Change the HTML only to replace an Approved view with a Draft (unapproved) marked under revision.
- **Next:** [02-sources.md](02-sources.md) after [finishing the interview](#finishing-the-interview) or drafting an adoption baseline.

Print this once, right after reading this file and before any other tool call, even when the request already supplies every decision:

```text
STRADDLE_PROGRESS {"skill":"straddle-plan","step":"01-decisions"}
```

Follow [interview.md](../references/interview.md). Ask one question at a time, whether the developer runs Plan directly or through Wizard. Wait for the answer without printing `STRADDLE_HANDOFF`. Never launch Wizard automatically or start a second agent. Open Companion only on explicit developer opt-in as [companion.md](../references/companion.md) directs.

## Before asking anything

Read `straddle-integration-plan.md` directly at the repository root before looking up references or writing anything. A directory listing can omit the plan. Only a file-not-found result for that exact path means you can create it. If the plan exists but you can't read it, stop and ask the developer to restore access. Never reconstruct a saved plan from the conversation.

Use the saved Status, Decisions, and Glossary. On a revision, correction, or invalid approval, immediately replace `- Plan state: Approved` with `- Plan state: Draft` (or `- Plan state: Blocked` if a decision blocks implementation). Replace the entire approval line, including the hash, with `- Approval: none`. Replace any Approved `straddle-plan-visual.html` with a **Draft (unapproved)** marked **Under revision**. Do both before editing decisions, asking a question, or ending the turn, even if the correction contradicts the product model and you can't record an answer yet.

Read [straddle-best-practices](../../straddle-best-practices/SKILL.md). Look for `straddle-setup.md`, `package.json`, and lockfiles. Read the matches and search the relevant source directories. Check the request and those sources against:

- **The repository.** Check agent instructions, manifests, and lockfiles first. If neither the manifests nor the lockfiles declare the Straddle SDK, stop looking for it. Otherwise check the local version in step 2. Find existing payment or bank-linking providers, user, order, and account models, routes and handlers where payments belong, webhook handlers, and tests.
- **The product model.** The best-practices reference for each branch in play, from the table below.

When `straddle-integration-plan.md` doesn't exist yet, create it with the title, the Status lines `- Plan state: Draft` and `- Approval: none` (plus `- Plan origin: adopted` in adopt mode), and the Decisions, Glossary, and Unresolved decisions sections of [plan-template.md](../references/plan-template.md). Step 3 fills in the rest.

Save the developer's answer to the last question before looking up the next branch. If they accepted your recommendation, record the full answer with source `developer, accepted recommendation`. A missing reference on this turn doesn't reopen that answer. Keep every settled answer that still holds. Record decisions the repository or Setup settles without a question number, with source `file:line` or `Setup`. Don't ask them again. The framework or language alone settles none of them. If the code, Setup, and saved decisions disagree, flag the conflict and cite both sides. Ask which applies instead of guessing.

When the prompt carries Straddle Wizard context lines, record them with accurate provenance:

- Entries under `Developer choices from the Straddle Wizard:` have source `developer` (flag a conflict if repository evidence disagrees).
- `Payment updates: webhook endpoint, the Wizard's default; the developer didn't choose it.` is a supported default (`assumption (default)`), never `developer`. In adopt mode (`Plan origin: adopted`), record it as `assumption` (never `assumption (default)`). Still check repository constraints before approval.
- `Payment updates: <type>, found in the repo (...); the developer didn't choose it.` must be verified in code and recorded with `<file:line>`, never silently replaced with the webhook default.

If you can't read a reference at its bundled path, don't search for other installations. Keep every settled row, including the SDK and product rules. Name each unreadable file in your reply, for example `funding-and-reconciliation.md`. Never use memory or this step in place of the missing reference to add or cite product requirements such as E.164 phone numbers, return codes, or endpoints. Log each blocked decision as `open` with the unreadable reference in `Why`. Keep any existing question number. For a blocked branch you haven't asked about, leave the `#` column blank. Never assign it a `Q<n>` number in the Decisions table or your reply. Ask the next question you can support. If none remains, pause and ask for the reference back. Don't recommend an answer or close a blocked branch until you can read its reference.

## Baseline adoption (adopt mode)

When invoked in adopt mode (`straddle-wizard adopt` or adopting an existing Straddle integration into a reviewable baseline plan):

- Inspect the existing Straddle code first (installed SDK, client setup, `Straddle-Account-Id` usage, customer, Bridge, paykey, charge, and payout calls, webhook, FIFO, or polling handlers, configuration, and tests). Edit no application code, read no `.env*` files or secrets, and run no remote writes.
- Start the baseline with `- Plan state: Draft`, `- Approval: none`, and `- Plan origin: adopted`. On a review turn, resume the Decisions log; keep every answer the developer already confirmed.
- Record choices observed in code but not yet confirmed by the developer with source `inferred from <file:line>`. Record any choice the code does not confirm with source `assumption` (Plan's recommendation) or answer `Unresolved`. Never write `assumption (default)` in adopt mode (`Plan origin: adopted`), keeping the adopt-mode approval gate fail-closed until the developer confirms those choices.
- List every open question and unverified assumption under `## Unresolved decisions`, naming Plan's recommended answer and whether it blocks implementation.
- Never treat an `inferred from <file:line>` or `assumption` row as a settled developer decision. When the developer confirms an inferred choice during review, update its source to `developer` (or `developer (confirmed from <file:line>)`).
- When drafting a reviewable baseline in one pass, proceed to [02-sources.md](02-sources.md) with all inferred choices, assumptions, and open questions explicitly recorded so steps 3 to 5 leave a `Draft` (or `Blocked`) baseline for explicit developer review.

## The design tree

Use these tables to decide what to explore, not as a questionnaire. Focus the interview on business and payment decisions the developer's business must make. Establish who pays whom, on whose behalf, and who bears the risk (a checkout page alone doesn't tell us whether this is a direct store sale, SaaS, or a marketplace). Follow the money in this app: for example, reversal after shipment in a store, invoice reopen timing in an invoicing app, or authorization and funding-account liquidity for supplier payouts. Explain consequences and challenge conflicting answers.

Skip branches the answers rule out, such as payouts for a charges-only integration or onboarding for a direct one. Add branches for risks you find, such as existing provider code or orders fulfilled before payment. Wait on any decision that depends on an open branch, including a risk you just found. If a row covers independent decisions, ask about them on separate turns.

### Business and payment decisions

Ask one open decision per turn from this table when not already settled by the repository, Setup, or the developer:

| Decision | Opens after | What to settle | Reference |
| --- | --- | --- | --- |
| Integration type | nothing | direct (`account`), SaaS, or marketplace | [platforms](../../straddle-best-practices/references/platforms.md) |
| Products | nothing | Pay by Bank charges, payouts, or both | [charges](../../straddle-best-practices/references/charges.md), [payouts](../../straddle-best-practices/references/payouts.md) |
| Bank connection | nothing | If the repository or developer confirms the app uses Plaid Link with processor tokens, offer exactly two options: keep Link with `createPlaidPaykey` (`POST /v1/bridge/plaid`) or switch to the Bridge widget. Recommend keeping Link to preserve the existing flow. Explain that switching gives customers Straddle's native bank-linking experience. Don't offer Quiltt or run a generic checklist. Plaid Transfer and Identity Verification belong to Migrate. For other connections, use the guidance below. | [Bridge and paykeys](../../straddle-best-practices/references/bridge-and-paykeys.md) |
| Customer review | integration type | Who decides reviews (your team with a queue or Straddle), and what a `rejected` customer sees. Explain that a customer in `review` can check out and Straddle holds the payment until the decision. Don't ask whether to block checkout. If the app fulfills before `paid`, ask how the business handles the held order. Recommend waiting for the charge to reach `paid` before fulfillment. Neither verification nor release of the hold means the bank paid. | [customers and identity](../../straddle-best-practices/references/customers-identity.md) |
| Paykey review and blocks | bank connection | who decides paykeys in `review`, and what happens on an R29 block and its one-time unblock | [Bridge and paykeys](../../straddle-best-practices/references/bridge-and-paykeys.md) |
| Identity mapping | integration type | how a buyer maps to a Straddle customer, and on platforms to an embedded account, by `external_id`. Check which IDs the app has for a returning buyer. If the mapping is open, ask which ID to use. Recommend and offer only mappings the reference's identity rules allow. | [customers and identity](../../straddle-best-practices/references/customers-identity.md) |
| Consent | charges | how consent is collected (`internet` or `signed`) and where the record is kept | [ACH timing and consent](../../straddle-best-practices/references/ach-timing-and-consent.md) |
| Payout timing and funding | payouts | when the recipient's money is available, and keeping the linked bank account funded, since the `payout_withdrawal` comes first | [payouts](../../straddle-best-practices/references/payouts.md) |
| Account model | SaaS or marketplace | how your businesses map to embedded accounts | [platforms](../../straddle-best-practices/references/platforms.md) |
| Acting-account switching | account model | how the app selects and switches the acting account | [account scope](../../straddle-best-practices/references/account-scope.md) |
| SDK | nothing | TypeScript, Python, Ruby, C#, or Go (only when not settled by the repository, Setup, or the developer) | [best-practices versions](../../straddle-best-practices/SKILL.md#current-versions) |
| App behavior per status | products, notification path | what the app does on `paid`, `failed`, holds, and `reversed` after `paid`, including a return after fulfillment. If the policy is open, ask what should happen to a shipped order when the bank returns the payment with R01. Record the payment reversal separately from the order decision. Never assume automatic cancellation or retry | [charges](../../straddle-best-practices/references/charges.md), [returns and disputes](../../straddle-best-practices/references/returns-and-disputes.md) |
| Refunds and resubmits | app behavior per status | whether the app refunds a `paid` charge (`refundCharge`, a payout linked to the charge) and when it resubmits (`insufficient_funds` only: an R01 or R09 return, or a failed balance check, which is `failed` with `source` `watchtower` and no return code) | [refunds and resubmits](../../straddle-best-practices/references/refunds-and-resubmits.md), [charges](../../straddle-best-practices/references/charges.md) |
| Browser coverage | products, bank connection | Only for an existing app with a browser payment path and no browser suite, ask "Add a browser regression suite?" Name the tool and dependencies. A decline keeps the offline handler tests. Reuse an existing suite. Include browser coverage in a new browser app's plan without a separate question. Skip browser tests for a backend-only flow. | Repository test configuration and [plan template](../references/plan-template.md#payment-regression-tests) |

Settle the primary method first. Recommend the Bridge widget (`POST /v1/bridge/initialize` for a session token) by default. Bridge is Straddle's native bank-linking product and gives customers the best experience. Recommend Plaid (`POST /v1/bridge/plaid`) or Quiltt (`POST /v1/bridge/quiltt`) only if the app already uses that provider.

The Bridge widget already supports manual entry of routing and account numbers, so reserve `createBankAccountPaykey` (`POST /v1/bridge/bank_account`) for existing bank accounts moving to Straddle, not as a manual-entry fallback. Settle a secondary method only when the app needs one, such as migrating stored accounts while new customers use Bridge.

### Supported defaults

Record each applicable row unnumbered with source `assumption (default)` once its `Opens after` prerequisite is settled. Explain these defaults in the plan and review so the developer can override any of them, and do not ask about them as numbered interview questions unless a concrete trigger below holds (or the developer raises the topic directly):

| Decision | Opens after | Default to record | Reference | Ask or adjust only when |
| --- | --- | --- | --- | --- |
| Notification path | nothing | `webhook endpoint` (one signed HTTP POST per event to a public HTTPS URL; guide: `https://docs.straddle.com/webhooks/overview/101`) | [notifications](../../straddle-best-practices/references/notifications.md) | Existing FIFO or polling consumer in repo (verify and record with `file:line`, never overwrite); multiple conflicting endpoint types in repo (ask which to keep); positive evidence the service has no inbound HTTP server or is outbound-only (ask, recommending Advanced: polling endpoint); explicit developer request for strict ordering (FIFO) or outbound-only (polling); timed status-polling loop (keep webhook default unless outbound-only, and add a File changes row replacing the loop). |
| Paykey storage | bank connection | store paykey `id` and label on the app record, encrypt the full token server-side, never log it or send it to the browser | [Bridge and paykeys](../../straddle-best-practices/references/bridge-and-paykeys.md) | The app has a concrete vault, tenancy, or secret-storage constraint that changes custody. |
| Your identifiers | identity mapping | app record ID as `external_id`, order and user IDs in `metadata` where accepted | [The object chain](../../straddle-best-practices/references/bridge-and-paykeys.md#the-object-chain) | The app lacks a stable record ID. |
| Duplicate events | notification path | store each `event_id` durably with the state update and ignore repeats | [receiving-webhooks](../../straddle-best-practices/references/receiving-webhooks.md) | The receiving service has no durable store or a transaction boundary prevents safe deduplication. A general worry about duplicates calls for a brief reassurance explaining this default, not a numbered interview question. |
| Read strategy | notification path | local projection fed by events, cache cleared by events and review decisions with a safety TTL, no per-row reads (correlate logs or activity views by the object chain) | [Reading from Straddle](../../straddle-best-practices/references/webhooks.md#reading-from-straddle), [The object chain](../../straddle-best-practices/references/bridge-and-paykeys.md#the-object-chain) | A concrete freshness, retention, or database constraint changes it. |
| Onboarding | account model | hosted iframe for customer-facing platform onboarding; Sandbox accounts created through the API after preview and approval | [platforms](../../straddle-best-practices/references/platforms.md) | The developer asks for a custom onboarding UI (explain what Straddle supports). |
| Reconciliation | products | match funding events by funding event `id` to bank deposits and by payment `id` to orders | [funding and reconciliation](../../straddle-best-practices/references/funding-and-reconciliation.md) | An existing ledger or export requires a different key. |
| Balance check | charges, bank connection | `config.balance_check: enabled` (changeable recommendation, not an immutable product rule; never offer `required` when creating paykeys from routing and account numbers) | [charges](../../straddle-best-practices/references/charges.md) | The developer asks to change balance-check behavior. |

One product rule is not a decision. Never ask it:

- **Customer phone.** Every customer create needs `phone` in E.164 ([customers and identity](../../straddle-best-practices/references/customers-identity.md)). Record it as a Decisions row with no number, source `customers-identity.md`, and when the app's user model has no phone, that the app collects one where the user signs up.

## Ask one question per turn

Record the developer's answers and recompute the frontier after each reply. Choose the highest-impact open business decision (or triggered default) whose prerequisites are settled and whose reference you can read. Prefer a decision that changes which branches apply. For example, SaaS payouts need an account model, but direct charges don't.

After an interruption or correction, resume from `straddle-integration-plan.md`. Update the affected rows and ask only the next eligible `open` question with its original number. Don't repeat settled answers or ask all remaining questions at once.

For the decision you choose:

- Read its reference. Use the format in [interview.md](../references/interview.md). Explain the tradeoff and give a `Recommended:` answer with a one-line reason from the repository or reference. Never offer to accept a list of defaults.
- Offer only what Straddle supports. When the developer wants to learn a status by reading a charge or payout again and again, explain that the polling endpoint is the supported way to pull events, and offer it. Do not plan a read loop.
- Show a picture with [show-me.md](../../straddle-best-practices/references/show-me.md) when it settles a question faster than prose, such as a sequence of `paid` and then `reversed` after the order shipped.
- Before you end the turn, log the question with `open` in the Answer column. Use the same number in the log and reply. Start at `Q1` if the log has no numbers. For each new question, continue from the highest number in the log.

## Changing an answer

When the developer changes an earlier decision during the interview, at the summary, or after approval:

1. Immediately clear any prior approval before editing decisions or asking a question: replace `- Plan state: Approved` with `- Plan state: Draft` (or `- Plan state: Blocked`), replace the approval line with `- Approval: none`, and replace any Approved `straddle-plan-visual.html` with **Draft (unapproved)** marked **Under revision**. If Companion is connected, discard any queued selection and sync `{"question":null}` first.
2. Update the changed row in place with the new answer, source, and reason.
3. Walk every row across both the business decisions and supported defaults tables whose `Opens after` depends directly or transitively on the changed decision:
   - **Ruled out** by the new answer (for example, changing from SaaS to direct rules out Account model, Onboarding, and Acting-account switching; changing from payouts to charges rules out Payout timing and funding): delete the row, and remove its derived sections and file changes when rewriting the plan in step 3.
   - **Still holds:** keep the row untouched with its same answer, source, and question number.
   - **No longer holds (business decision):** set Answer to `open`, clear its Source, keep its original `Q<n>` number if it had one, and ask it on the next eligible turn.
   - **No longer holds (supported default):** re-derive and update the row with `assumption (default)` (or `assumption` in adopt mode, where `Plan origin: adopted` never writes `assumption (default)`) without asking unless a trigger now holds. If the developer previously recorded an explicit override (such as `config.balance_check: required`) that becomes incompatible after an upstream change, reopen it with Answer `open`, clear its Source, keep its original `Q<n>` number (if it had one), and ask rather than silently replacing or keeping an incompatible override.
4. Never re-ask unaffected settled questions.

## Recording answers

Record every valid answer in the Decisions log, even if the developer volunteers several in one message or in the initial request. Include the source and reason. Update existing rows in place. Leave unasked decisions unnumbered, including supported defaults and any item you defer as `Unresolved`.

| When | Answer / Source to record | Shown as |
| --- | --- | --- |
| The developer answers | Their answer, source `developer`, and their reason or evidence | Confirmed choices |
| The developer accepts the recommendation | The full answer as you gave it, source `developer, accepted recommendation`, and the reason (keep accepted parts such as resubmit conditions on later turns) | Confirmed choices |
| The developer confirms an inferred choice from baseline adoption | The confirmed answer, source `developer` or `developer (confirmed from <file:line>)`, and the reason | Confirmed choices |
| Settled by repository evidence, Setup, or a product rule | The verified fact or rule, unnumbered, source `<file:line>`, `Setup`, or `<reference>.md` (for example `customers-identity.md`) | Confirmed choices |
| A supported engineering default applies (greenfield, no trigger) | The default answer, unnumbered, source `assumption (default)` (single canonical spelling Plan writes) | Recommendations and assumptions |
| The developer doesn't know | Briefly explain why the recommendation matters or its tradeoff; record your recommendation with source `assumption`, say so, and move to the next open decision (never assume permission to add a browser suite to an existing app; leave it unresolved without explicit developer permission) | Recommendations and assumptions |
| Observed in code during baseline adoption (`Plan origin: adopted`) | Observed choice, unnumbered, source `inferred from <file:line>`, or `assumption` if code doesn't confirm it (never `unverified` and never `assumption (default)` in adopt mode) | Recommendations and assumptions |
| Open question, blocked by unreadable reference, or developer hasn't decided | `open` (keeping existing `Q<n>`, or unnumbered if blocked by an unreadable reference) or `Unresolved` (unnumbered, also listed under `## Unresolved decisions` with your recommendation and whether it blocks implementation; includes adding a browser suite to an existing app without explicit developer permission) | What needs a decision (blocking items also under Blockers) |
| The developer contradicts the product model or code | Don't record the incorrect answer; cite the reference or `<file:line>`, explain the conflict with a concrete scenario, and re-ask only that question with a corrected recommendation | What needs a decision |

Classification precedence is strict: the leading source token determines precedence, except that an `open`, `Unresolved`, blank, or placeholder Answer overrides any Source token — open (`open`, `Unresolved`, blank, or placeholder) overrides recommendation or assumption (`assumption (default)`, `assumption`, `inferred from <file:line>`; readers also classify legacy `default (...)`, `recommended`, `recommendation`, and `unverified` under **Recommendations and assumptions**), which overrides developer answer (`developer...`), which overrides repo/Setup/product-rule evidence. A parenthesized qualifier like `(assumption)` overrides `developer` (so a malformed source like `developer (assumption)` stays under **Recommendations and assumptions**, never **Confirmed choices**), while `developer, accepted recommendation` stays under **Confirmed choices**.

Recommendations and defaults never count as plan approval. Approving the reviewed Draft Markdown plan approves the reviewed defaults shown in it alongside the developer's answers, covering only the listed code changes.

When the developer uses a word that means something else in Straddle, ask what they mean, use Straddle's term from then on, and add the settled term to the Glossary. "Refund" is a real Straddle operation: `refundCharge` returns money from a `paid` charge as a payout linked to it. It isn't cancelling a charge, which works only before `pending`, and it isn't a return (`reversed`), which the customer's bank starts. "Account" can mean the app's user, a Straddle customer, or an embedded account.

If a term or an unclear answer needs clarification, make that the turn's only question. Keep the row `open` and include the recommendation and reason. Use a concrete scenario that tests the answer. For example, if the bank returns a charge with R01 after shipment, ask what the business does next. Don't invent a collections policy.

## Finishing the interview

When no open branch remains, summarize the decisions with their sources and reasons using the same four headings as review: **Confirmed choices**, **Recommendations and assumptions** (label each supported default with `(default)` and each `assumption` row with the word `assumption`), **What needs a decision** (label any deferred item `Unresolved`), and **Blockers** (write "None" under any empty heading). Include the Glossary with each term's definition. Say explicitly that confirming the summary approves neither `straddle-integration-plan.md` nor any Sandbox write. Ask the developer to confirm or correct the summary. Wait for confirmation before step 2. If they correct it, follow [Changing an answer](#changing-an-answer) and resume with the next open decision or the revised summary.

Handle these explicit instructions without asking for another confirmation:

- If the log already settles every branch and the developer asks you to write the plan, that's their confirmation.
- If the developer explicitly tells you to take your recommendations for everything left and write the plan, record each remaining open business decision as `developer, accepted recommendation` with its reason, keep already-recorded `assumption (default)` rows labeled as defaults for review (unless the developer explicitly accepted them), and proceed to step 2 without approving the plan. Never suggest this shortcut. A general yes does not authorize adding a browser suite to an existing app. Leave that choice `Unresolved` without explicit permission.
- If the developer can't answer more now, mark the remaining questions `Unresolved` with your recommendations and go to step 2. Step 3 marks the plan `Blocked` if any of them blocks implementation.
- If the developer refuses to choose an integration type or SDK, print `STRADDLE_ABORT` with that reason and stop.

**Summary for step 2:** that the plan's Decisions log holds every decision with its source, the assumptions and unresolved items, and the repository facts the interview found.
