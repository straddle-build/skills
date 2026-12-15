#!/usr/bin/env bash
set -euo pipefail
case_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bash "$case_dir/../straddle-plan-guest-checkout-identity/scaffold.sh"
cat > straddle-integration-plan.md <<'PLAN'
# Straddle integration plan

## Status

- Plan state: Draft
- Approval: none

## Decisions

| # | Decision | Answer | Source | Why |
| --- | --- | --- | --- | --- |
| | SDK | TypeScript, `@straddlecom/straddle` 1.0.4 | `package.json:9` | Already installed. |
| | Integration type | direct | developer | One roaster sells coffee on its own site. |
| | Products | Pay by Bank charges only | developer | The shop collects payment for beans. |
| | Bank connection | Bridge widget | developer | The shop doesn't collect bank details. |
| | Notification path | webhook endpoint | developer | The shop has a public HTTPS endpoint. |
| | Identity mapping | Store the customer ID on a stable guest record keyed by shopper ID. | developer | A returning guest must reuse one customer. |
| Q1 | App behavior per status | open | | |

## Glossary

- None yet.

## Unresolved decisions

- None yet.
PLAN
plugin_root=$(cd "$case_dir/../.." && pwd)
mkdir -p "$HOME/.claude/plugins/cache/straddle/straddle"
ln -sfn "$plugin_root" "$HOME/.claude/plugins/cache/straddle/straddle/0.1.0"
