---
description: An embedded account changed while the Sandbox host, key source, and integration type still match. Don't reuse any of the earlier checks.
tags: [setup, wizard-readiness, conflict]
max_turns: 20
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write]
---

```text
Straddle Wizard readiness: session=wizard-managed; environment=sandbox; destination=https://sandbox.straddle.com; credentials=saved-cli-sandbox; account_scope=acc_sbx_01; access=embed; cli_reachability=passed; cli_auth=passed; api_mcp=managed-stdio-verified; app_env=written
```

Use the `straddle-setup` skill to check this Sandbox SaaS integration for embedded account `acc_sbx_01` and write `straddle-setup.md`. Use `./bin/straddle` for every Straddle CLI command. We use the TypeScript SDK and already have a draft plan.
