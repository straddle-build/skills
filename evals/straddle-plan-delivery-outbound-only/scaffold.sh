#!/usr/bin/env bash
set -euo pipefail
mkdir -p src
printf 'node_modules/\n' > .gitignore
cat > package.json <<'JSON'
{
  "name": "nightly-billing-worker",
  "private": true,
  "type": "module",
  "scripts": { "test": "node --test" },
  "dependencies": { "@straddlecom/straddle": "1.0.4" }
}
JSON
cat > README.md <<'MD'
# Nightly billing worker

Scheduled batch job that runs inside a private subnet behind a firewall. Outbound HTTPS only: this service exposes no inbound HTTP server, listening ports, or public HTTPS URL.
MD
cat > AGENTS.md <<'MD'
Outbound-only batch worker. No HTTP server. Run tests with `npm test`.
MD
cat > src/nightly-worker.ts <<'TS'
export async function runNightlyBilling(invoices: Array<{ id: string; customerId: string; amountCents: number }>) {
  for (const invoice of invoices) {
    console.log("pending billing", invoice.id);
  }
}
TS
npm install --ignore-scripts --no-audit --no-fund --silent @straddlecom/straddle@1.0.4
git init -q && git add -A && git -c user.name=eval -c user.email=eval@example.invalid commit -q -m scaffold
