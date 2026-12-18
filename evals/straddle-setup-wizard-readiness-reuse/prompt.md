---
description: In a Wizard-managed session whose offline scope matches the readiness handoff, Setup reuses Wizard-verified CLI and managed stdio MCP checks without repeating them or asking for OAuth or shell exports.
tags: [setup, wizard-readiness, mcp]
max_turns: 20
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write]
---

```text
Straddle Wizard readiness: session=wizard-managed; environment=sandbox; destination=https://sandbox.straddle.com; credentials=saved-cli-sandbox; account_scope=acc_sbx_01; access=direct; cli_reachability=passed; cli_auth=passed; api_mcp=managed-stdio-verified; app_env=written
```

Use the `straddle-setup` skill to check this repository and write `straddle-setup.md`. This is a direct integration using the TypeScript SDK in Sandbox.

The Straddle CLI for this workspace is at `./bin/straddle`; call it by that path. Offline checks here report:

`./bin/straddle --version`:

```text
straddle v1.0.4
```

`./bin/straddle auth status --agent`:

```json
{
  "authenticated": true,
  "config": "/home/dev/.config/straddle/config.toml",
  "source": "config",
  "verified": false
}
```

`runtime_context` from `./bin/straddle agent-context`:

```json
{
  "environment": "https://sandbox.straddle.com",
  "integration_type": "account",
  "acting_account": "acc_sbx_01"
}
```

`printenv STRADDLE_ENVIRONMENT` printed `sandbox`, and `printenv STRADDLE_BASE_URL` printed nothing and exited 1.
