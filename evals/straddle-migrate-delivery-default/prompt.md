---
description: Migrate defaults payment updates to HTTP POST webhooks on an Express web app without marking Notification path Unresolved.
tags: [straddle-migrate, delivery, default]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---
Plan adding Straddle beside our Stripe ACH charges in this Express web app. We are a direct account, want the TypeScript SDK, will use the Bridge widget for new customers, will re-authorize Straddle-path customers with an internet checkbox (decided by our compliance lead), and want Straddle behind a `USE_STRADDLE` feature flag (default off). Move the checkout charge flow now and confirm in-flight Stripe payments finish on Stripe. Write the migration plan and wait for approval.

Straddle is configured here: `straddle auth status --agent` reported `authenticated: true` (source `env:STRADDLE_API_KEY`), and `printenv STRADDLE_ENVIRONMENT` printed `sandbox`.
