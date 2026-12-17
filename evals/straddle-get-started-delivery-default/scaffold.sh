#!/usr/bin/env bash
set -euo pipefail
mkdir -p src
cat > package.json <<'JSON'
{
  "name": "coffee-shop",
  "private": true,
  "type": "module",
  "dependencies": { "express": "4.21.2" }
}
JSON
cat > src/server.ts <<'TS'
import express from "express";

const app = express();
app.use(express.json());
app.post("/checkout", (_req, res) => res.status(501).json({ error: "not implemented" }));
app.listen(3000);
TS
git init -q && git add -A && git -c user.name=eval -c user.email=eval@example.invalid commit -q -m scaffold
