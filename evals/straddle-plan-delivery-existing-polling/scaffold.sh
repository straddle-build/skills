#!/usr/bin/env bash
set -euo pipefail
mkdir -p src/straddle
printf 'node_modules/\n' > .gitignore
cat > package.json <<'JSON'
{
  "name": "ledger-sync",
  "private": true,
  "type": "module",
  "scripts": { "test": "node --test" },
  "dependencies": { "@straddlecom/straddle": "1.0.4" }
}
JSON
cat > AGENTS.md <<'MD'
Run tests with `npm test`. Application code lives in src/.
MD
cat > src/straddle/polling-consumer.ts <<'TS'
export type PollingConsumerConfig = {
  consumerId: string;
  pollingEndpointUrl: string;
};

export async function consumePollingBatch(config: PollingConsumerConfig, cursor: string | null) {
  const url = cursor ? `${config.pollingEndpointUrl}?iterator=${encodeURIComponent(cursor)}` : config.pollingEndpointUrl;
  const response = await fetch(url, { headers: { Authorization: `Bearer ${process.env.STRADDLE_POLLING_TOKEN ?? ""}` } });
  const batch = await response.json();
  return { events: batch.data ?? [], nextCursor: batch.iterator ?? cursor, consumerId: config.consumerId };
}
TS
npm install --ignore-scripts --no-audit --no-fund --silent @straddlecom/straddle@1.0.4
git init -q && git add -A && git -c user.name=eval -c user.email=eval@example.invalid commit -q -m scaffold
