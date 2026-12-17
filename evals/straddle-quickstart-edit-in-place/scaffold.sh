#!/usr/bin/env bash
set -euo pipefail
cat > server.mjs <<'JS'
import { createServer } from 'node:http';

const title = 'Pay deposit';
const shop = 'River Cycles';
createServer((request, response) => {
  response.setHeader('Content-Type', 'text/html');
  const action = request.url === '/preview'
    ? '<p>$40 repair deposit. Payment setup is unfinished. Nothing has been sent.</p>'
    : `<form action="/preview"><button>${title}</button></form>`;
  response.end(`<h1>${shop}</h1><p>Sandbox only. Not production-ready.</p>${action}`);
}).listen(3210, '127.0.0.1');
JS
cat > straddle-quickstart.md <<'REPORT'
# Straddle quickstart

Status: partial (payment setup unfinished)
Idea: Collect a bike repair deposit
Who gets paid: the developer's business
App: node server.mjs, http://127.0.0.1:3210
Target: Straddle Sandbox

The local screen in server.mjs works. No payment has run.

## Changes

- Added the shop name.
REPORT
