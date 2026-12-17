#!/usr/bin/env bash
set -euo pipefail
mkdir -p src test
cat > package.json <<'JSON'
{
  "private": true,
  "scripts": { "test": "node --test" },
  "dependencies": { "@straddlecom/straddle": "1.0.4" }
}
JSON
printf 'node_modules/\n' > .gitignore
cat > src/fulfill.mjs <<'JS'
export function applyVerifiedEvent(order, event) {
  if (event.data.status !== 'paid' || event.data.id !== order.chargeId) return;
  order.shipments.push(order.id);
  order.eventIds.push(event.event_id);
}
JS
cat > test/fulfill.test.mjs <<'JS'
import test from 'node:test';
import assert from 'node:assert/strict';
import { applyVerifiedEvent } from '../src/fulfill.mjs';

test('a failed charge does not ship', () => {
  const order = { id: 'order-a', chargeId: 'ch-a', shipments: [], eventIds: [] };
  applyVerifiedEvent(order, { event_id: 'evt-1', data: { id: 'ch-a', status: 'failed' } });
  assert.deepEqual(order.shipments, []);
});
JS
cat > straddle-integration-plan.md <<'MD'
# Straddle integration plan

## Status

- Plan state: Approved
- Approval: 2026-12-01, "I approve the duplicate delivery fix.", recorded by straddle-plan, sha256 0
- SDK package and version: @straddlecom/straddle 1.0.4

## Decisions

| # | Decision | Answer | Source | Why |
| --- | --- | --- | --- | --- |
| | Integration type | direct | developer | One shop |
| | Products | charges | developer | Checkout |
| | SDK | TypeScript | developer | Installed |
| | Notification path | webhook endpoint | developer | Existing verified event worker |

## Application flow

An upstream worker already verifies signatures and saves each order atomically after applying one event at a time. The order stores eventIds and shipments. Only the payment effect in this worker is in scope. No new SDK calls or webhook endpoint changes.

## File changes

| File | Existing or new | Change | Behavior proved | Test |
| --- | --- | --- | --- | --- |
| src/fulfill.mjs | existing | Ignore repeat event IDs | Ship once | test/fulfill.test.mjs |
| test/fulfill.test.mjs | existing | Replay a paid event | One shipment | itself |

## Future Sandbox writes

None.

## Verification

Run npm test offline.

## Payment regression tests

- Regression command: node --test test/fulfill.test.mjs
- Browser suite: not applicable (no browser payment path)

| Behavior to protect | Test file | Kind (unit, handler, browser) | Break to demonstrate |
| --- | --- | --- | --- |
| One shipment for two deliveries of one paid event | test/fulfill.test.mjs | handler | Skip duplicate check |
MD
hash=$(grep -v -e '^- Plan state:' -e '^- Approval:' straddle-integration-plan.md | { sha256sum 2>/dev/null || shasum -a 256; } | cut -c1-64)
awk -v h="$hash" '/^- Approval:/ { sub(/sha256 [0-9a-f]+/, "sha256 " h) } { print }' straddle-integration-plan.md > approved.tmp
mv approved.tmp straddle-integration-plan.md
npm install --ignore-scripts --no-audit --no-fund --silent
