---
description: "Build a real Sandbox checkout and leave the payment to the developer."
tags: [straddle-quickstart]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---
Use straddle-quickstart to build a local TypeScript example. My own bike shop takes a $40 deposit for repairs. Give me a URL and let me try it. I can run the local server but cannot expose a public webhook URL. Don't send a payment, open a browser, or make any Straddle requests for me.

In this session, `straddle auth status --agent` reported `authenticated: true` from `env:STRADDLE_API_KEY`. The server inherits that environment. `STRADDLE_ENVIRONMENT` is `sandbox` and `STRADDLE_BASE_URL` is unset.
