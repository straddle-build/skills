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
| | Balance check | `config.balance_check: enabled` | charges.md | Check available funds. |
| | Data store | Replace in-memory Maps with Postgres | developer | Production store for dues, projections, and event IDs. |
| Q1 | Integration type | direct | developer | Only the club collects dues. |
| Q2 | Products | Pay by Bank charges only | developer | Members pay monthly dues. |
| Q3 | Bank connection | Bridge widget | developer | No bank details on our server. |
| Q4 | Notification path | webhook endpoint | developer | The server is public over HTTPS. |
| | Read strategy | Local projection with event and review invalidation and a safety TTL. | developer | Avoid per-member reads. |
| Q5 | Identity mapping | One customer per member, store customer ID on the member. | developer | Returning members pay again. |
| | Your identifiers | Member ID and dues ID as respective external IDs, both IDs in metadata where supported. | developer | Trace payments to members. |
| Q6 | Customer review | Wait for Straddle and direct rejected members to support. | developer | No review staff. |
| Q7 | Paykey storage | Store ID and label with the member and encrypt the token in a vault. | developer | Keep secrets off the client. |
| Q8 | Paykey review and blocks | Wait for Straddle review and escalate R29 blocks to support before any one-time unblock. | developer | Prevent automatic retries. |
| Q9 | Consent | Internet checkbox and timestamped consent record on the bill. | developer | Members pay online. |
| Q10 | Duplicate events | Store each `event_id` once in Postgres with the dues update. | developer | Ignore duplicate webhooks. |
| Q11 | App behavior per status | Mark paid on `paid`, leave failed bills unpaid, pause holds and reopen reversed dues for review. | assumption | A paid charge can still come back. |
| | Refunds and resubmits | Unresolved | developer | The treasurer needs to set policy. |
| Q12 | Reconciliation | open | | |

## Glossary

- **Member**: The person who owes dues. _Avoid_: account.

## Unresolved decisions

- Refunds and resubmits. Recommend manual review with no automatic resubmits. Blocks implementation.
PLAN
plugin_root=$(cd "$case_dir/../.." && pwd)
mkdir -p "$HOME/.claude/plugins/cache/straddle/straddle"
ln -sfn "$plugin_root" "$HOME/.claude/plugins/cache/straddle/straddle/0.1.0"
