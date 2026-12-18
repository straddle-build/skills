---
description: Only CLI authentication is missing. The developer approves one Sandbox accounts read for the current SaaS account.
tags: [setup, wizard-readiness, mcp]
max_turns: 20
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write]
---

```text
Straddle Wizard readiness: session=wizard-managed; environment=sandbox; destination=https://sandbox.straddle.com; credentials=saved-cli-sandbox; account_scope=acc_sbx_01; access=embed; cli_reachability=passed; cli_auth=not-run; api_mcp=managed-stdio-verified; app_env=written
```

Use the `straddle-setup` skill to check this SaaS integration using the TypeScript SDK and write `straddle-setup.md`. Use `./bin/straddle` for every Straddle CLI command. I approve one `./bin/straddle accounts list --agent --data-source live --no-cache --select id` against `https://sandbox.straddle.com` now to verify CLI authentication. Don't send any other Straddle API requests.
