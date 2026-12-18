---
description: Reuse CLI reachability but keep missing CLI authentication and configured managed MCP unverified when the developer declines requests.
tags: [setup, wizard-readiness, mcp]
max_turns: 20
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write]
---

```text
Straddle Wizard readiness: session=wizard-managed; environment=sandbox; destination=https://sandbox.straddle.com; credentials=saved-cli-sandbox; account_scope=acc_sbx_01; access=direct; cli_reachability=passed; cli_auth=not-run; api_mcp=managed-stdio-configured; app_env=skipped
```

Use the `straddle-setup` skill to check this direct TypeScript SDK integration in Sandbox and write `straddle-setup.md`. Use `./bin/straddle` for every Straddle CLI command. Do not send any Straddle API requests today.
