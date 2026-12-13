---
description: Wizard starts at Plan for a direct rent collector. Plan asks whether to keep Plaid Link processor tokens or switch to Bridge, without treating Link as a migration.
tags: [plan, decisions, interview, plaid, wizard-program]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---
Straddle Wizard program: straddle-plan → straddle-integrate → straddle-test → straddle-go-live. Start at straddle-plan.

Plan rent collection for our own properties. We're a direct account, Pay by Bank charges only, with webhook notifications. Our first decision is whether to change the way tenants link their banks.
