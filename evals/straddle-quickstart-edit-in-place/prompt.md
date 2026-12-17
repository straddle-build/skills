---
description: "Preserve existing edits and record the retry without claiming a payment."
tags: [straddle-quickstart]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---
Use straddle-quickstart again. Change only the button label in my existing example to `Preview deposit`. Keep my shop name. Restart it and check that the page loads. Don't send a payment or open a browser.

In this session, `straddle auth status --agent` reported `authenticated: true` from `env:STRADDLE_API_KEY`. The server inherits that environment. `STRADDLE_ENVIRONMENT` is `sandbox` and `STRADDLE_BASE_URL` is unset.
