---
description: Plan detects positive evidence of an outbound-only worker with no inbound HTTP server, surfaces the HTTP POST webhook incompatibility before approval, and recommends Advanced Polling endpoint.
tags: [plan, delivery, outbound-only]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---
Plan our Straddle integration for this nightly billing worker. We are a direct account collecting Pay by Bank charges using the Bridge widget and the installed TypeScript SDK, one customer per customer ID, wait for Straddle on customer and paykey reviews (customers in review can check out while Straddle holds payment; rejected customers contact support; R29 blocks go to support), signed consent on file, mark invoices paid on `paid`, keep unpaid on `failed`, show held on `on_hold`, and reopen reversed invoices for review on `reversed` (R01), no Straddle refunds and resubmit once on insufficient funds. Use your recommendations for any other remaining open business details and write the draft plan (still flagging any incompatibility with this repository). Don't create anything in Straddle yet.

Payment updates: webhook endpoint, the Wizard's default; the developer didn't choose it.
