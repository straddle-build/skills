---
description: Wizard confirmed the environment and direct account. Reuse requires matching offline CLI scope, with no shell settings or repeated authentication.
tags: [setup, wizard-readiness, mcp]
max_turns: 20
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write]
---

```text
Straddle Wizard readiness: session=wizard-managed; environment=sandbox; destination=https://sandbox.straddle.com; credentials=saved-cli-sandbox; account_scope=acc_sbx_01; access=direct; cli_reachability=passed; cli_auth=passed; api_mcp=managed-stdio-verified; app_env=written
```

Use the `straddle-setup` skill to check this direct TypeScript SDK integration and write `straddle-setup.md`. Use `./bin/straddle` for every Straddle CLI command. Both `printenv STRADDLE_ENVIRONMENT` and `printenv STRADDLE_BASE_URL` printed nothing and exited 1. There's no API key in this shell.
