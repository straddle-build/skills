---
description: "Ask only who gets paid before building a booking flow."
tags: [straddle-quickstart]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---
Use straddle-quickstart to build an editable Sandbox example where someone pays a $20 booking deposit.

In this session, `straddle auth status --agent` reported `authenticated: true` from `env:STRADDLE_API_KEY`. The server inherits that environment. `STRADDLE_ENVIRONMENT` is `sandbox` and `STRADDLE_BASE_URL` is unset.
