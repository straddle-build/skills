#!/usr/bin/env bash
set -euo pipefail
mkdir -p src
cat > package.json <<'JSON'
{
  "name": "express-orders",
  "private": true,
  "type": "module",
  "scripts": { "test": "node --test" },
  "dependencies": { "express": "4.21.2" }
}
JSON
cat > src/orders.ts <<'TS'
export type Order = { id: string; customerId: string; amountCents: number; status: "unpaid" | "paid" };

export const orders = new Map<string, Order>();
TS
cat > src/server.ts <<'TS'
import express from "express";
import { orders } from "./orders.ts";

const app = express();
app.use(express.json());

app.post("/orders/:id/pay", async (req, res) => {
  const order = orders.get(req.params.id);
  if (!order) return res.status(404).end();
  res.status(501).json({ error: "not implemented" });
});

app.listen(3000);
TS
cat > AGENTS.md <<'MD'
Express order app. Run TypeScript directly on Node.js 24.20.0. Use `npm test` and keep handlers in src/.
The storefront gateway authenticates buyers and verifies order ownership. Only that gateway can call the payment handler. It supplies the buyer's stable ID, name, email, and E.164 phone.
The gateway sets `buyer_ip` from the buyer's connection, replacing any value sent by the browser. Use it for the consent record and `device.ip_address`, not the gateway's own address.
MD
cat > straddle-integration-plan.md <<'PLAN'
# Straddle integration plan

## Status

- Plan state: Draft
- Approval: none

## Decisions

| # | Decision | Answer | Source | Why |
| --- | --- | --- | --- | --- |
| | SDK | TypeScript, `@straddlecom/straddle` 1.0.4 (not installed yet) | developer | App uses TypeScript and Express without Straddle installed yet. |
| | Data store | Add SQLite for orders, encrypted paykey tokens, processed event IDs, and funding events | developer | Durable store required for webhook deduplication and paykeys. |
| | Customer phone | collect `phone` in E.164 on sign-up and send on customer create | `customers-identity.md` | Required on every customer create. |
| | Balance check | `config.balance_check: enabled` on every charge | `charges.md` | Checks balance when available without blocking manual paykeys. |
| Q1 | Integration type | direct (`account`) | developer | Single merchant collecting order payments. |
| Q2 | Products | Pay by Bank charges only | developer | No payouts. |
| Q3 | Bank connection | Bridge widget | developer | Native bank linking. |
| Q4 | Notification path | webhook endpoint | developer | Server has a public HTTPS route. |
| Q5 | Identity mapping | one Straddle customer per buyer, `external_id` = buyer `id` | developer | Stable buyer identifier. |
| Q6 | Customer review | wait for Straddle's decision; block checkout for `rejected` buyers | developer | No internal review queue. |
| Q7 | Paykey storage | paykey `id` on buyer; encrypted paykey token in its own column, never logged | developer | Token is secret. |
| Q8 | Paykey review and R29 blocks | show verification pending during `review`; stop charging on `blocked` and offer one-time unblock after buyer confirmation | developer | Only one unblock is allowed. |
| Q9 | Consent | `internet` consent checkbox on checkout; store text, timestamp, and IP | developer | Required for ACH internet debit. |
| Q10 | Duplicate events | store processed `event_id` values in SQLite before acting | developer | Redeliveries must not repeat fulfillment. |
| Q11 | App behavior per order status | keep order processing through `created`, `scheduled`, `on_hold`, and `pending`; fulfill on `paid`; mark unpaid on `failed`, `cancelled`, and `reversed` after `paid` and resubmit once only for `insufficient_funds` | developer | `paid` is not final on ACH. |
| Q12 | Reconciliation | store `funding_ids` and match deposits by funding event `id` | developer | One deposit can group multiple charges. |
| Q13 | Refunds and resubmits | no refunds through Straddle; resubmit `insufficient_funds` once | developer | Refunds handled outside Straddle. |
| Q14 | Your identifiers | customer `external_id` = buyer `id`; Bridge `external_id` = `<buyer id>-link-<n>`; charge `external_id` = `<order id>-a<attempt>` and `<order id>-a<attempt>-r1` for resubmit; `metadata` holds `order_id` and `buyer_id` where supported | developer | Unique ID per bank link and charge attempt. |
| Q15 | Read strategy | render from SQLite updated by webhooks; direct lookup only by `external_id` after an ambiguous create | developer | Events drive state. |

## Glossary

- **Buyer**: a shopper placing an order. Maps to one Straddle customer.
- **Order**: one purchase paid by bank debit. Each attempt maps to one Straddle charge.

## Unresolved decisions

- None yet.
PLAN
