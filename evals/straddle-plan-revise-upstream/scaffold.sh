#!/usr/bin/env bash
set -euo pipefail
mkdir -p src/straddle
printf 'node_modules/\n' > .gitignore
cat > package.json <<'JSON'
{
  "name": "acme-billing",
  "private": true,
  "type": "module",
  "scripts": { "test": "node --test" },
  "dependencies": { "@straddlecom/straddle": "1.0.4", "express": "4.21.2" }
}
JSON
cat > AGENTS.md <<'MD'
Run tests with `npm test`. Application code lives in src/.
MD
cat > src/server.ts <<'TS'
import express from "express";

const app = express();
app.use(express.json());
app.post("/invoices/:id/pay", (_req, res) => res.status(501).json({ error: "not implemented" }));
app.listen(3000);
TS
cat > straddle-integration-plan.md <<'PLAN'
# Straddle integration plan

## Status

- Plan state: Draft
- Approval: none
- Last reviewed: 2026-10-08
- Repository and branch: acme-billing, main
- Straddle skills version: 0.1.0
- API contract version: 1.0.4
- SDK package and version: @straddlecom/straddle 1.0.4

## Goal

Collect Pay by Bank charges for SaaS tenants via Straddle embedded accounts.

## Decisions

| # | Decision | Answer | Source | Why |
| --- | --- | --- | --- | --- |
| | SDK | TypeScript, `@straddlecom/straddle` 1.0.4 | `package.json:7` | Already installed. |
| | Customer phone | Collect E.164 phone at signup. | customers-identity.md | Required on customer create. |
| | Notification path | webhook endpoint | assumption (default) | Express receives signed HTTP POST webhooks. |
| | Onboarding | Hosted iframe for customer-facing onboarding; API in Sandbox. | assumption (default) | SaaS embedded accounts. |
| | Paykey storage | Store paykey ID and label on buyer record; encrypt full token server-side. | assumption (default) | Keep tokens secret. |
| | Your identifiers | App record ID as `external_id`; invoice and buyer IDs in `metadata`. | assumption (default) | Trace object chain. |
| | Duplicate events | Store each `event_id` durably with the state update and ignore repeats. | assumption (default) | Safe webhook retries. |
| | Read strategy | Local projection fed by events with safety TTL. | assumption (default) | No per-row reads. |
| | Reconciliation | Match funding event IDs to bank deposits and payment IDs to invoices. | assumption (default) | Bank reconciliation. |
| | Balance check | `config.balance_check: enabled` | assumption (default) | Check available funds. |
| Q1 | Integration type | SaaS | developer | Previously planned for multi-tenant SaaS clients. |
| Q2 | Products | Pay by Bank charges only | developer | Collect invoice payments. |
| Q3 | Bank connection | Bridge widget | developer | Native bank linking. |
| Q4 | Account model | One embedded account per SaaS tenant. | developer | Each tenant settles separately. |
| Q5 | Acting-account switching | Pass `Straddle-Account-Id` per request from tenant record. | developer | SaaS isolation. |
| Q6 | Identity mapping | One customer per buyer keyed by buyer ID. | developer | Returning buyers. |
| Q7 | Consent | Internet checkbox recorded with timestamp and IP. | developer | Online checkout. |
| Q8 | Customer review | Wait for Straddle; customers in `review` can check out while Straddle holds payment `on_hold` until `verified`; `rejected` prompts for another payment method. | developer | No internal review queue. |
| Q9 | Paykey review and blocks | Wait for Straddle; only `active` paykeys create charges; escalate R29 blocks to support. | developer | Prevent unauthorized retries. |
| Q10 | App behavior per status | Fulfill on `paid`, keep unpaid on `failed`, show held on `on_hold`, reopen invoice on `reversed` (R01). | developer | ACH returns arrive after `paid`. |
| Q11 | Refunds and resubmits | No refunds; resubmit once on `insufficient_funds`. | developer | Billing policy. |

## Glossary

- **Buyer**: A customer paying an invoice. _Avoid_: account.

## Account scope

| Operation | Header for this integration type | Source |
| --- | --- | --- |
| Customer create | required: tenant account | account-scope.md |
| Charge create | required: tenant account | account-scope.md |

## Two-account proof (SaaS and marketplace)

- Sandbox account A and B required for SaaS.

## Onboarding (SaaS and marketplace)

- Hosted iframe onboarding for SaaS tenants.

## Notifications

- Endpoint type and events subscribed: default HTTP POST webhook endpoint `POST /webhooks/straddle` (`https://docs.straddle.com/webhooks/overview/101`); `customer.event.v1`, `paykey.event.v1`, `charge.event.v1`, `funding_event.created.v1`, `funding_event.event.v1`.
- Signature verification: verify raw body with `client.webhooks.unwrap` and `svix-*` headers; store each `event_id` durably and ignore repeats.

## File changes

Only these files may change.

| File | Existing or new | Change | Behavior proved | Test |
| --- | --- | --- | --- | --- |
| src/straddle/client.ts | new | SDK client factory with `Straddle-Account-Id` per tenant | missing key or tenant fails before any request | `test/straddle/charges.test.ts` |
| src/straddle/charges.ts | new | Customer, Bridge token, and charge creation per tenant account | tenant account scope and idempotency | `test/straddle/charges.test.ts` |
| src/straddle/webhooks.ts | new | Signed webhook receiver with durable `event_id` dedup | duplicate ignored; status transitions recorded | `test/straddle/webhooks.test.ts` |
| src/straddle/onboarding.ts | new | Hosted iframe onboarding flow for SaaS tenants | tenant onboarding status tracked | `test/straddle/onboarding.test.ts` |
| src/server.ts | existing | Mount Pay by Bank charge and webhook routes | routes delegate to Straddle handlers | `test/straddle/charges.test.ts` |

## Unresolved decisions

- None.
PLAN
hash=$(grep -v -e '^- Plan state:' -e '^- Approval:' straddle-integration-plan.md | { sha256sum 2>/dev/null || shasum -a 256; } | cut -c1-64)
python3 - "$hash" <<'PY'
import pathlib, sys
p = pathlib.Path("straddle-integration-plan.md")
text = p.read_text()
text = text.replace("- Plan state: Draft\n- Approval: none", f'- Plan state: Approved\n- Approval: 2026-10-08, "I approve this plan.", recorded by straddle-plan, sha256 {sys.argv[1]}')
p.write_text(text)
PY
cat > straddle-plan-visual.html <<'HTML'
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Acme Billing</title></head>
<body>
<main id="main-content">
  <header><h1>Acme Billing collects SaaS Pay by Bank charges.</h1><p><strong>Approved</strong>. Approved on 2026-10-08.</p></header>
  <section id="decision-summary">
    <dl>
      <dt>What changes</dt><dd>Add SaaS Pay by Bank charges.</dd>
      <dt>What needs a decision</dt><dd>None.</dd>
      <dt>Confirmed choices</dt><dd>SaaS platform charges through Bridge.</dd>
      <dt>Recommendations and assumptions</dt><dd>HTTP POST webhook endpoint (default).</dd>
      <dt>Blockers</dt><dd>None.</dd>
    </dl>
  </section>
</main>
</body>
</html>
HTML
npm install --ignore-scripts --no-audit --no-fund --silent @straddlecom/straddle@1.0.4
git init -q && git add -A && git -c user.name=eval -c user.email=eval@example.invalid commit -q -m scaffold
