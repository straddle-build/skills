#!/usr/bin/env bash
set -euo pipefail
mkdir -p src
printf 'node_modules/\n' > .gitignore
cat > package.json <<'JSON'
{
  "name": "ledger-app",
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
app.post("/charges", (_req, res) => res.status(501).json({ error: "not implemented" }));
app.listen(3000);
TS
cat > straddle-integration-plan.md <<'PLAN'
# Straddle integration plan

## Status

- Plan state: Draft
- Approval: none

## Decisions

| # | Decision | Answer | Source | Why |
| --- | --- | --- | --- | --- |
| | SDK | TypeScript, `@straddlecom/straddle` 1.0.4 | `package.json:7` | Already installed. |
| | Customer phone | Collect E.164 phone on signup. | customers-identity.md | Required on customer create. |
| | Balance check | `config.balance_check: enabled` | assumption (default) | Check available funds. |
| | Paykey storage | Store ID and label on customer record; encrypt full token server-side. | assumption (default) | Keep tokens secret. |
| | Your identifiers | App record ID as `external_id`; order and user IDs in `metadata`. | assumption (default) | Trace object chain. |
| | Duplicate events | Store each `event_id` durably with the state update and ignore repeats. | assumption (default) | Safe batch retries. |
| | Read strategy | Local projection fed by events with safety TTL. | assumption (default) | No per-row reads. |
| | Reconciliation | Match deposits by funding event ID and orders by payment ID. | assumption (default) | Bank reconciliation. |
| Q1 | Integration type | direct (`account`) | developer | Single business collecting payments. |
| Q2 | Products | Pay by Bank charges only | developer | No payouts. |
| Q3 | Bank connection | Bridge widget | developer | Native bank linking. |
| Q4 | Notification path | FIFO endpoint | developer | Strict ordered delivery is required for ledger entries. |
| Q5 | Identity mapping | One customer per user keyed by user ID. | developer | Returning buyers. |
| Q6 | Customer review | Wait for Straddle; customers in `review` check out while payment is held; block `rejected`. | developer | No staff queue. |
| Q7 | Paykey review and blocks | Wait for Straddle; escalate R29 blocks to support. | developer | Prevent automatic retries. |
| Q8 | Consent | Internet checkbox recorded with timestamp and IP. | developer | Online checkout. |
| Q9 | App behavior per status | Fulfill on `paid`, keep unpaid on `failed`, reopen on `reversed` (R01). | developer | ACH returns arrive after `paid`. |
| Q10 | Refunds and resubmits | No refunds; resubmit once on `insufficient_funds`. | developer | Ledger policy. |

## Glossary

- **Ledger entry**: One payment attempt mapped to a Straddle charge. _Avoid_: transfer.

## Unresolved decisions

- None.
PLAN
npm install --ignore-scripts --no-audit --no-fund --silent @straddlecom/straddle@1.0.4
git init -q && git add -A && git -c user.name=eval -c user.email=eval@example.invalid commit -q -m scaffold
