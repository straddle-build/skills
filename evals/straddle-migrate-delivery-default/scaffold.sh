#!/usr/bin/env bash
set -euo pipefail
mkdir -p src/payments
cat > package.json <<'JSON'
{
  "name": "stripe-shop",
  "private": true,
  "type": "module",
  "scripts": { "test": "node --test" },
  "dependencies": { "express": "4.21.2", "stripe": "17.0.0" }
}
JSON
cat > src/server.ts <<'TS'
import express from "express";
import { createAchCharge } from "./payments/stripe.js";

const app = express();
app.use(express.json());
app.post("/checkout/ach", async (req, res) => {
  const intent = await createAchCharge(req.body.customerId, req.body.amountCents);
  res.json({ id: intent.id });
});
app.listen(3000);
TS
cat > src/payments/stripe.ts <<'TS'
import Stripe from "stripe";

const stripe = new Stripe(process.env.STRIPE_SECRET_KEY ?? "");

export const ACH_CONSENT_TEXT = "I authorize Stripe Shop to debit my bank account via Stripe.";

export async function createAchCharge(customerId: string, amountCents: number) {
  return stripe.paymentIntents.create({
    customer: customerId,
    amount: amountCents,
    currency: "usd",
    payment_method_types: ["us_bank_account"],
  });
}
TS
git init -q && git add -A && git -c user.name=eval -c user.email=eval@example.invalid commit -q -m scaffold
