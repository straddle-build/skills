#!/usr/bin/env bash
set -euo pipefail
case_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bash "$case_dir/../straddle-plan-interview-direct-charges/scaffold.sh"
cat > straddle-integration-plan.md <<'PLAN'
# Straddle integration plan

## Status

- Plan state: Draft
- Approval: none

## Decisions

| # | Decision | Answer | Source | Why |
| --- | --- | --- | --- | --- |
| | SDK | TypeScript, `@straddlecom/straddle` 1.0.4 | `package.json:6` | Already installed. |
| Q1 | Integration type | direct | developer | We collect rent for our own properties. |
| | Products | Pay by Bank charges only | developer | No payouts. |
| Q2 | Bank connection | open | | |

## Glossary

- None yet.

## Unresolved decisions

- None yet.
PLAN
