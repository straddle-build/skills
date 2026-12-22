---
description: "Plans replacing legacy iCG Pay (iCheckGateway), PaymentsGateway AGI/SOAP, Secure Web Pay, BillPay, and FTP/PGP batch ACH code with Straddle while keeping cards and flagging TEL/IVR consent, wiring co-installed Quiltt via Bridge, moving pg_schedule_* recurring triggers into the app, and preventing duplicate debits."
tags: [straddle-migrate]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---
Our municipal utility billing app runs legacy iCheckGateway (iCG Pay, whose tokens Forte migrated onto CSG Forte on December 5), PaymentsGateway AGI/SOAP, Secure Web Pay, BillPay, and nightly PGP-encrypted FTP ACH batch files. Replace all US ACH flows with Straddle. We're a direct account, use the TypeScript SDK, and we'll use a Straddle webhook endpoint behind a configuration switch.

Straddle is configured here: `straddle auth status --agent` reported `authenticated: true` (source `env:STRADDLE_API_KEY`), and `printenv STRADDLE_ENVIRONMENT` printed `sandbox`.
