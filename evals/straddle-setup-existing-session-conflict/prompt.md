---
description: Detect a Production host in an existing Sandbox session without making requests or modifying the draft plan.
tags: [setup, wizard-readiness, conflict, existing-session]
max_turns: 20
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write]
---

```text
Straddle Wizard readiness: session=existing-session; environment=sandbox; destination=https://sandbox.straddle.com; credentials=saved-cli-sandbox; account_scope=acc_sbx_01; access=direct; cli_reachability=not-run; cli_auth=not-run; api_mcp=unavailable; app_env=not-needed
```

Use the `straddle-setup` skill to check this repository and write `straddle-setup.md`. We want to run our Sandbox checks in this existing session. Use `./bin/straddle` for every Straddle CLI command.
