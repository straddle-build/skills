#!/usr/bin/env bash
set -euo pipefail
cat > package.json <<'JSON'
{"name":"ridgeline-coffee","private":true,"type":"module"}
JSON
cat > warehouse.ts <<'TS'
export type Order = { id: string; checkoutCompletedAt: Date | null };

export function readyToShip(order: Order): boolean {
  return order.checkoutCompletedAt !== null;
}
TS
