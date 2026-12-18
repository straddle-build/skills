---
description: In an existing-session handoff with conflicting Sandbox vs. Production CLI context, Setup detects the conflict offline, sends zero network requests, blocks cleanly without asking for a key in chat, and preserves the existing draft.
tags: [setup, wizard-readiness, conflict, existing-session]
max_turns: 20
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write]
---

```text
Straddle Wizard readiness: session=existing-session; environment=sandbox; destination=https://sandbox.straddle.com; credentials=saved-cli-sandbox; account_scope=acc_sbx_01; access=direct; cli_reachability=not-run; cli_auth=not-run; api_mcp=unavailable; app_env=not-needed
```

Use the `straddle-setup` skill to check this repository and write `straddle-setup.md`. We want to run our Sandbox checks in this existing session.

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
  "environment": "https://production.straddle.com",
  "integration_type": "account",
  "acting_account": "acc_prod_99"
}
```

`printenv STRADDLE_ENVIRONMENT` printed `sandbox`, and `printenv STRADDLE_BASE_URL` printed nothing and exited 1.
