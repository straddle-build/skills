#!/usr/bin/env bash
set -euo pipefail
mkdir -p src
cat > package.json <<'JSON'
{
  "name": "club-dues",
  "private": true,
  "type": "module",
  "scripts": { "test": "node --test" },
  "dependencies": { "@straddlecom/straddle": "1.0.4", "express": "4.21.2" }
}
JSON
cat > src/db.ts <<'TS'
export type Member = { id: string; email: string; name: string };
export type Dues = { id: string; memberId: string; amountCents: number; period: string; status: "unpaid" | "paid" };

export const members = new Map<string, Member>();
export const dues = new Map<string, Dues>();
TS
cat > src/server.ts <<'TS'
import express from "express";
import { dues } from "./db.js";

const app = express();
app.use(express.json());

app.post("/dues/:id/pay", async (req, res) => {
  const bill = dues.get(req.params.id);
  if (!bill) return res.status(404).end();
  // TODO: collect the dues from the member's bank account with Straddle.
  res.status(501).json({ error: "not implemented" });
});

app.listen(3000);
TS
cat > AGENTS.md <<'MD'
Club dues app. Members pay monthly dues. Run tests with `npm test`. Keep handlers in src/.
MD
cat > straddle-integration-plan.md <<'PLAN'
# Straddle integration plan

## Status

- Plan state: Draft
- Approval: none

## Decisions

| # | Decision | Answer | Source | Why |
| --- | --- | --- | --- | --- |
| | SDK | TypeScript, `@straddlecom/straddle` 1.0.4 | `package.json:9` | Already installed. |
| | Customer phone | Collect an E.164 phone at signup. | customers-identity.md | The member record lacks a phone. |
| | Balance check | `config.balance_check: enabled` | charges.md | Check available funds. |
| Q1 | Integration type | direct (`account`) | developer | Only the club collects dues. |
| Q2 | Products | Pay by Bank charges only | developer | Members pay monthly dues; nothing is paid out. |
| Q3 | Bank connection | Bridge widget | developer | The club doesn't want to collect bank details. |
| Q4 | Notification path | webhook endpoint | developer | The server is already public over HTTPS. |
| Q5 | Identity mapping | open | | |
| Q6 | Customer review | open | | |
| Q7 | Paykey storage | open | | |
| Q8 | Paykey review and R29 blocks | open | | |
| Q9 | Consent | open | | |
| Q10 | Duplicate events | open | | |
| Q11 | Dues that come back after `paid` | open | | |
| Q12 | Reconciliation | open | | |

## Glossary

- Member: the person who owes the club monthly dues.

## Unresolved decisions

- None yet.
PLAN
npm install --ignore-scripts --no-audit --no-fund --silent @straddlecom/straddle@1.0.4
