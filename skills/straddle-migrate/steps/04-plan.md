# Step 4: Plan

- **Needs:** summaries from steps 2 and 3.
- **Tools:** Read. Write for `straddle-migration-plan.md` at the repository root only.
- **Next:** [05-approval.md](05-approval.md).

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-migrate","step":"04-plan"}
```

When step 1 found a valid recorded approval, and steps 2 and 3 found nothing the plan doesn't already say (no new call site, file, answer, or `Unresolved` item, and no listed file changed since the plan), keep `straddle-migration-plan.md` byte for byte. Don't rewrite it, and go to step 5, which continues on that approval. Anything new means a refreshed plan, written as below, and the earlier approval no longer applies.

Write `straddle-migration-plan.md` from [../references/plan-template.md](../references/plan-template.md). Replace every placeholder with evidence, a saved or developer answer (from an existing `straddle-migration-plan.md`, `straddle-integration-plan.md`, or step 3), a verified existing repo endpoint (`path:line`), a supported default (such as `webhook endpoint (default)` with the webhook guide link and Advanced note when no saved choice or existing endpoint overrides it), or `Unresolved`. Write `- Plan state: Draft`, or `Blocked` when an `Unresolved` item or an actually incompatible resolved delivery path (such as HTTP POST webhook or FIFO on an outbound-only app without an existing or confirmed `polling endpoint`) affects a listed file — never mark `Blocked` solely because an outbound-only app uses a verified existing or developer-chosen `polling endpoint`. Always write `- Approval: none`: a new or refreshed plan carries no approval until step 5 records one.

The **Authorized modifications** table is the contract for step 6. List every file to create or modify, one row each, with:

- the path
- `create` or `modify (additive)`
- what is added, in one sentence
- the flow and the step 2 call site it serves

Do not list a file with `delete`, `rename`, or `replace`; those are outside this skill. A modification row for a file that had uncommitted changes in the step 2 baseline is not allowed; list it under **Blocked** instead and ask the developer.

The plan must also fill, from the step 2 behavior list and step 3 answers:

- **Status mapping**: one row per provider status or event the code uses, in the template's table for its resource: a payment status for payments (such as Plaid Transfer), a customer status for identity (such as Plaid Identity Verification, mapped as the provider reference says), and a paykey status for standalone bank-account verification (such as Forte Verify). Use only the Straddle statuses listed in the template, and never map an identity or paykey verification status to a payment status.
- **Returns, corrections, and retries**, for payment flows: `failed` vs `reversed` handling, who handles notifications of change, which codes may be retried, and how fatal-return accounts are blocked. For each idempotency key formula (create, resubmit, or retry), record its derivation and resulting length, prefix included; each must be 10 to 40 characters. An identity-only migration writes `None: no payment flow` here and still records the customer create's key formula.
- **Consent**, for payment flows: the existing wording, the decision and who made it (or `Unresolved`), and `consent_type` per flow.
- **Verification**: tests for each status mapping table, and Sandbox scenarios of the same resource, as the template says. An identity-only migration plans no payment tests.
- **Bank accounts on the Straddle path** and **In-flight payments**, as the template states them. An identity-only migration writes `None: no payment flow` in each.
- **Not moved**, in its own section: customer records, bank accounts, provider tokens, mandates and authorizations, and payment history.

Write nothing else in this step.

**Summary for step 5:** the plan path, the authorized-modification count, and open `Unresolved` items.
