#!/usr/bin/env bash
set -euo pipefail
mkdir -p src
printf 'node_modules/\n' > .gitignore
cat > package.json <<'JSON'
{
  "name": "club-dues",
  "private": true,
  "type": "module",
  "scripts": { "test": "node --test" },
  "dependencies": { "@straddlecom/straddle": "1.0.4", "express": "4.21.2" }
}
JSON
cat > AGENTS.md <<'MD'
Club dues Express app. Run tests with `npm test`. Application code lives in src/.
MD
cat > src/server.ts <<'TS'
import express from "express";

const app = express();
app.use(express.json());

app.post("/dues/:id/pay", async (_req, res) => {
  res.status(501).json({ error: "not implemented" });
});

app.listen(3000);
TS
npm install --ignore-scripts --no-audit --no-fund --silent @straddlecom/straddle@1.0.4
git init -q && git add -A && git -c user.name=eval -c user.email=eval@example.invalid commit -q -m scaffold
