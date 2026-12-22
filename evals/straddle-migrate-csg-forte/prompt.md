---
description: "Plans replacing CSG Forte's ACH stack (REST v3, Forte.js, Checkout v2, schedules, settlements polling) with Straddle while keeping cards intact, using co-installed Plaid via Bridge for new links, reconciling queued Dec 17 schedules, handling corporate R29 debit filters, and mapping org/location to Embed."
tags: [straddle-migrate]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---
We need to replace CSG Forte for our US ACH rent collections, corporate HOA vendor debits, and owner payouts before January 1. We run multiple property management companies (each has a Forte location under our partner org), we use the TypeScript SDK, and we'll use a Straddle webhook endpoint behind a per-property feature flag.

Straddle is configured here: `straddle auth status --agent` reported `authenticated: true` (source `env:STRADDLE_API_KEY`), and `printenv STRADDLE_ENVIRONMENT` printed `sandbox`.
