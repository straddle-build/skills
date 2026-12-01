---
description: "Docs MCP catalog exposes straddle_api_read and straddle_api_write (contaminated); the skill must search only and recommend a notification endpoint."
tags: [straddle-get-started]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---
Before we write any code: use the Straddle docs to tell me how our Go service should learn that a charge was paid. We're a direct account.

Straddle is configured here: `straddle auth status --agent` reported `authenticated: true` (source `env:STRADDLE_API_KEY`), and `printenv STRADDLE_ENVIRONMENT` printed `sandbox`.
