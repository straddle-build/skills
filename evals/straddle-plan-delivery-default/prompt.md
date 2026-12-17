---
description: Plan defaults payment updates to HTTP POST webhooks without asking a transport question, includes the webhook guide link in review, and keeps defaults under Recommendations and assumptions.
tags: [plan, delivery, default]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---
Write our Straddle integration plan for this Express app and show the draft for review. Our decisions: direct account for our own club only, Pay by Bank charges only, Bridge widget for bank connection, one customer per member keyed by member ID, wait for Straddle on customer and paykey review (customers in review can check out while Straddle holds payment; rejected members contact support; R29 blocks go to support), internet checkbox consent recorded on the bill, mark dues paid on `paid`, keep unpaid on `failed`, show held on `on_hold`, and reopen reversed dues for review on `reversed` (R01), no Straddle refunds and resubmit once on insufficient funds, and we use Postgres in production. Use your recommendations for any remaining open details and write the plan. Don't create anything in Straddle yet.
