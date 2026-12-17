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

If you can't read a reference at its bundled path, don't search for other installations. Keep every settled row, including the SDK and product rules. Name each unreadable file in your reply, for example `funding-and-reconciliation.md`. Never use memory or this step in place of the missing reference to add or cite product requirements such as E.164 phone numbers, return codes, or endpoints. Log each blocked decision as `open` with the unreadable reference in `Why`. Keep any existing question number. For a blocked branch you haven't asked about, leave the `#` column blank. Never assign it a `Q<n>` number in the Decisions table or your reply. Ask the next question you can support. If none remains, pause and ask for the reference back. Don't recommend an answer or close a blocked branch until you can read its reference.

## Baseline adoption (adopt mode)

When invoked in adopt mode (`straddle-wizard adopt` or adopting an existing Straddle integration into a reviewable baseline plan):

- Inspect the existing Straddle code first (installed SDK, client setup, `Straddle-Account-Id` usage, customer, Bridge, paykey, charge, and payout calls, webhook, FIFO, or polling handlers, configuration, and tests). Edit no application code, read no `.env*` files or secrets, and run no remote writes.
- Start the baseline with `- Plan state: Draft`, `- Approval: none`, and `- Plan origin: adopted`. On a review turn, resume the Decisions log; keep every answer the developer already confirmed.
- Record choices observed in code but not yet confirmed by the developer with source `inferred from <file:line>`. Record any choice the code does not confirm with source `assumption` (Plan's recommendation) or answer `Unresolved`.
- List every open question and unverified assumption under `## Unresolved decisions`, naming Plan's recommended answer and whether it blocks implementation.
- Never treat an `inferred from <file:line>` or `assumption` row as a settled developer decision. When the developer confirms an inferred choice during review, update its source to `developer` (or `developer (confirmed from <file:line>)`).
- When drafting a reviewable baseline in one pass, proceed to [02-sources.md](02-sources.md) with all inferred choices, assumptions, and open questions explicitly recorded so steps 3 to 5 leave a `Draft` (or `Blocked`) baseline for explicit developer review.

## The design tree

Use this table to decide what to explore, not as a questionnaire. Skip branches the answers rule out, such as payouts for a charges-only integration or onboarding for a direct one. Add branches for risks you find, such as existing provider code or orders fulfilled before payment. Wait on any decision that depends on an open branch, including a risk you just found. If a row covers independent decisions, ask about them on separate turns.

| Decision | Opens after | What to settle | Reference |
| --- | --- | --- | --- |
| Integration type | nothing | direct (`account`), SaaS, or marketplace | [platforms](../../straddle-best-practices/references/platforms.md) |
| Products | nothing | Pay by Bank charges, payouts, or both | [charges](../../straddle-best-practices/references/charges.md), [payouts](../../straddle-best-practices/references/payouts.md) |
| Bank connection | nothing | If the repository or developer confirms the app uses Plaid Link with processor tokens, offer exactly two options: keep Link with `createPlaidPaykey` (`POST /v1/bridge/plaid`) or switch to the Bridge widget. Recommend keeping Link to preserve the existing flow. Explain that switching gives customers Straddle's native bank-linking experience. Don't offer Quiltt or run a generic checklist. Plaid Transfer and Identity Verification belong to Migrate. For other connections, use the guidance below. | [Bridge and paykeys](../../straddle-best-practices/references/bridge-and-paykeys.md) |
| Paykey storage | bank connection | where the paykey `id` and label live, and where the token is kept as a secret | [Bridge and paykeys](../../straddle-best-practices/references/bridge-and-paykeys.md) |
| Customer review | integration type | Who decides reviews (your team with a queue or Straddle), and what a `rejected` customer sees. Explain that a customer in `review` can check out and Straddle holds the payment until the decision. Don't ask whether to block checkout. If the app fulfills before `paid`, ask how the business handles the held order. Recommend waiting for the charge to reach `paid` before fulfillment. Neither verification nor release of the hold means the bank paid. | [customers and identity](../../straddle-best-practices/references/customers-identity.md) |
| Paykey review and blocks | bank connection | who decides paykeys in `review`, and what happens on an R29 block and its one-time unblock | [Bridge and paykeys](../../straddle-best-practices/references/bridge-and-paykeys.md) |
| Identity mapping | integration type | how a buyer maps to a Straddle customer, and on platforms to an embedded account, by `external_id`. Check which IDs the app has for a returning buyer. If the mapping is open, ask which ID to use. Recommend and offer only mappings the reference's identity rules allow. | [customers and identity](../../straddle-best-practices/references/customers-identity.md) |
| Your identifiers | identity mapping | which app ID goes in `external_id` and which keys in `metadata` on each create that accepts them. Recommend the app's own record ID as `external_id` and its order ID and user ID as `metadata` keys. | [The object chain](../../straddle-best-practices/references/bridge-and-paykeys.md#the-object-chain) |
| Consent | charges | how consent is collected (`internet` or `signed`) and where the record is kept | [ACH timing and consent](../../straddle-best-practices/references/ach-timing-and-consent.md) |
| Payout timing and funding | payouts | when the recipient's money is available, and keeping the linked bank account funded, since the `payout_withdrawal` comes first | [payouts](../../straddle-best-practices/references/payouts.md) |
| Account model | SaaS or marketplace | how your businesses map to embedded accounts | [platforms](../../straddle-best-practices/references/platforms.md) |
| Onboarding | account model | hosted iframe onboarding for the customer-facing path, and Sandbox accounts created through the API for testing | [platforms](../../straddle-best-practices/references/platforms.md) |
| Acting-account switching | account model | how the app selects and switches the acting account | [account scope](../../straddle-best-practices/references/account-scope.md) |
| SDK | nothing | TypeScript, Python, Ruby, C#, or Go | [best-practices versions](../../straddle-best-practices/SKILL.md#current-versions) |
| Notification path | nothing | webhook endpoint (recommend it by default), FIFO endpoint, or polling endpoint, with the conditions in [notifications](../../straddle-best-practices/references/notifications.md) | [notifications](../../straddle-best-practices/references/notifications.md) |
| Duplicate events | notification path | where event IDs are stored so a repeat or redelivery is ignored | [receiving-webhooks](../../straddle-best-practices/references/receiving-webhooks.md) |
| Read strategy | notification path | how pages, lists, and polls read Straddle state. Recommend a local projection fed by events, a cache cleared by events and review decisions with a safety TTL, and no per-row reads. When the app shows logs or an activity view, recommend correlating by the object chain. | [Reading from Straddle](../../straddle-best-practices/references/webhooks.md#reading-from-straddle), [The object chain](../../straddle-best-practices/references/bridge-and-paykeys.md#the-object-chain) |
| App behavior per status | products, notification path | what the app does on `paid`, `failed`, holds, and `reversed` after `paid`, including a return after fulfillment. If the policy is open, ask what should happen to a shipped order when the bank returns the payment with R01. Record the payment reversal separately from the order decision. Never assume automatic cancellation or retry | [charges](../../straddle-best-practices/references/charges.md), [returns and disputes](../../straddle-best-practices/references/returns-and-disputes.md) |
| Refunds and resubmits | app behavior per status | whether the app refunds a `paid` charge (`refundCharge`, a payout linked to the charge) and when it resubmits (`insufficient_funds` only: an R01 or R09 return, or a failed balance check, which is `failed` with `source` `watchtower` and no return code) | [refunds and resubmits](../../straddle-best-practices/references/refunds-and-resubmits.md), [charges](../../straddle-best-practices/references/charges.md) |
| Reconciliation | products | how funding events are matched to the bank statement and to your orders | [funding and reconciliation](../../straddle-best-practices/references/funding-and-reconciliation.md) |
| Browser coverage | payment entry point | Only for an existing app with a browser payment path and no browser suite, ask "Add a browser regression suite?" Name the tool and dependencies. A decline keeps the offline handler tests. Reuse an existing suite. Include browser coverage in a new browser app's plan without a separate question. Skip browser tests for a backend-only flow. | Repository test configuration and [plan template](../references/plan-template.md#payment-regression-tests) |

Settle the primary method first. Recommend the Bridge widget (`POST /v1/bridge/initialize` for a session token) by default. Bridge is Straddle's native bank-linking product and gives customers the best experience. Recommend Plaid (`POST /v1/bridge/plaid`) or Quiltt (`POST /v1/bridge/quiltt`) only if the app already uses that provider.

The Bridge widget already supports manual entry of routing and account numbers, so reserve `createBankAccountPaykey` (`POST /v1/bridge/bank_account`) for existing bank accounts moving to Straddle, not as a manual-entry fallback. Settle a secondary method only when the app needs one, such as migrating stored accounts while new customers use Bridge.

Two product rules are not decisions. Don't ask them:

- **Customer phone.** Every customer create needs `phone` in E.164 ([customers and identity](../../straddle-best-practices/references/customers-identity.md)). Record it as a Decisions row with no number, source `customers-identity.md`, and when the app's user model has no phone, that the app collects one where the user signs up.
- **Balance check.** Record `config.balance_check: enabled` as a Decisions row with no number, source `charges.md`, as the recommendation ([charges](../../straddle-best-practices/references/charges.md)). Explain what another value changes only when the developer asks for one, and never offer `required` when the app creates paykeys from routing and account numbers.

## Ask one question per turn

Record the developer's answers and recompute the frontier after each reply. Choose the highest-impact open decision whose prerequisites are settled and whose reference you can read. Prefer a decision that changes which branches apply. For example, SaaS payouts need an account model, but direct charges don't.

After an interruption or correction, resume from `straddle-integration-plan.md`. Update the affected rows and ask only the next eligible `open` question with its original number. Don't repeat settled answers or ask all remaining questions at once.

For the decision you choose:

- Read its reference. Use the format in [interview.md](../references/interview.md). Explain the tradeoff and give a `Recommended:` answer with a one-line reason from the repository or reference. Never offer to accept a list of defaults.
- Offer only what Straddle supports. When the developer wants to learn a status by reading a charge or payout again and again, explain that the polling endpoint is the supported way to pull events, and offer it. Do not plan a read loop.
- Show a picture with [show-me.md](../../straddle-best-practices/references/show-me.md) when it settles a question faster than prose, such as a sequence of `paid` and then `reversed` after the order shipped.
- Before you end the turn, log the question with `open` in the Answer column. Use the same number in the log and reply. Start at `Q1` if the log has no numbers. For each new question, continue from the highest number in the log.

## Recording answers

Record every valid answer in the Decisions log, even if the developer volunteers several in one message or in the initial request. Include the source and reason. Update existing rows in place. Leave unasked decisions unnumbered, including any you defer as `Unresolved`.

| The developer | Record |
| --- | --- |
| answers | their answer, source `developer`, and their reason or the evidence it rests on |
| accepts the recommendation | the full answer as you gave it, source `developer, accepted recommendation`. Ask only about what remains open. For example, keep any accepted resubmit conditions when you reach Refunds and resubmits. |
| doesn't know | briefly explain why the recommendation matters or its tradeoff. Record your recommendation with source `assumption`, say so, and move to the next open decision. Leave adding a browser suite to an existing app `Unresolved` without explicit developer permission. |
| confirms an inferred choice from baseline adoption | the confirmed answer, source `developer` (or `developer (confirmed from <file:line>)`), and the reason |
| contradicts the product model or code | don't record the incorrect answer. Cite the reference or `file:line`, explain the conflict with a concrete scenario, and re-ask only that question with a corrected recommendation. |
| hasn't decided, and can't answer now | `Unresolved`, and add it to Unresolved decisions with your recommendation |

When the developer uses a word that means something else in Straddle, ask what they mean, use Straddle's term from then on, and add the settled term to the Glossary. "Refund" is a real Straddle operation: `refundCharge` returns money from a `paid` charge as a payout linked to it. It isn't cancelling a charge, which works only before `pending`, and it isn't a return (`reversed`), which the customer's bank starts. "Account" can mean the app's user, a Straddle customer, or an embedded account.

If a term or an unclear answer needs clarification, make that the turn's only question. Keep the row `open` and include the recommendation and reason. Use a concrete scenario that tests the answer. For example, if the bank returns a charge with R01 after shipment, ask what the business does next. Don't invent a collections policy.

## Finishing the interview

When no open branch remains, summarize the decisions with their sources and reasons, and include the Glossary with each term's definition. Label each item whose source is `assumption` with the word `assumption`, and each `Unresolved` item with the word `Unresolved`. Say explicitly that confirming the summary approves neither `straddle-integration-plan.md` nor any Sandbox write. Ask the developer to confirm or correct the summary. Wait for confirmation before step 2. If they correct it, update the log and resume with the next open decision or the revised summary.

Handle these explicit instructions without asking for another confirmation:

- If the log already settles every branch and the developer asks you to write the plan, that's their confirmation.
- If the developer explicitly tells you to take your recommendations for everything left and write the plan, record each remaining recommendation as `developer, accepted recommendation` with its reason and proceed to step 2. Never suggest this shortcut. A general yes does not authorize adding a browser suite to an existing app. Leave that choice `Unresolved` without explicit permission.
- If the developer can't answer more now, mark the remaining questions `Unresolved` with your recommendations and go to step 2. Step 3 marks the plan `Blocked` if any of them blocks implementation.
- If the developer refuses to choose an integration type or SDK, print `STRADDLE_ABORT` with that reason and stop.

**Summary for step 2:** that the plan's Decisions log holds every decision with its source, the assumptions and unresolved items, and the repository facts the interview found.
