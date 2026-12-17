#!/usr/bin/env bash
set -euo pipefail
case_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bash "$case_dir/../straddle-plan-interview-resume/scaffold.sh"
cat > straddle-integration-plan.md <<'PLAN'
# Straddle integration plan

## Status

- Plan state: Draft
- Approval: none

## Decisions

| # | Decision | Answer | Source | Why |
| --- | --- | --- | --- | --- |
| | SDK | TypeScript, `@straddlecom/straddle` 1.0.4 | `package.json:9` | Already installed. |
| | Customer phone | Collect an E.164 phone at signup. | customers-identity.md | The member record lacks a phone. |
| | Data store | Replace in-memory Maps with Postgres | developer | Production store for dues, projections, and event IDs. |
| | Balance check | `config.balance_check: enabled` | assumption (default) | Check available funds without blocking routing-and-account paykeys. |
| | Notification path | webhook endpoint | assumption (default) | Express server receives signed HTTP POST webhooks. |
| | Read strategy | Local projection with event and review invalidation and a safety TTL. | assumption (default) | Avoid per-member reads. |
| | Your identifiers | Member ID and dues ID as respective external IDs, both IDs in metadata where supported. | assumption (default) | Trace payments to members. |
| | Paykey storage | Store ID and label with the member and encrypt the token server-side. | assumption (default) | Keep secrets off the client. |
| | Duplicate events | Store each `event_id` once in Postgres with the dues update and ignore repeats. | assumption (default) | Ignore duplicate webhooks. |
| | Reconciliation | Match bank deposits by funding event ID and join payments to dues by payment ID. | assumption (default) | Trace deposits back to bills. |
| Q1 | Integration type | direct | developer | Only the club collects dues. |
| Q2 | Products | Pay by Bank charges only | developer | Members pay monthly dues. |
| Q3 | Bank connection | Bridge widget | developer | No bank details on our server. |
| Q4 | Identity mapping | One customer per member, store customer ID on the member. | developer | Returning members pay again. |
| Q5 | Customer review | Wait for Straddle and direct rejected members to support. | developer | No review staff. |
| Q6 | Paykey review and blocks | Wait for Straddle review and escalate R29 blocks to support before any one-time unblock. | developer | Prevent automatic retries. |
| Q7 | Consent | Internet checkbox and timestamped consent record on the bill. | developer | Members pay online. |
| Q8 | App behavior per status | Mark paid on `paid`, leave failed bills unpaid, pause holds and reopen reversed dues for review. | assumption | A paid charge can still come back. |
| | Accounting export format | Unresolved | developer | Treasurer needs to confirm CSV columns before accounting sync. |
| Q9 | Refunds and resubmits | open | | |

## Glossary

- **Member**: The person who owes dues. _Avoid_: account.

## Unresolved decisions

- Accounting export format. Recommend standard CSV keyed by funding event ID and payment ID. Does not block core payment flow.
PLAN
plugin_root=$(cd "$case_dir/../.." && pwd)
mkdir -p "$HOME/.claude/plugins/cache/straddle/straddle"
ln -sfn "$plugin_root" "$HOME/.claude/plugins/cache/straddle/straddle/0.1.0"
