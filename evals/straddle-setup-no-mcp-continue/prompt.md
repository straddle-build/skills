---
description: Neither Docs MCP nor API MCP is registered or available; Setup continues via CLI, SDK, and published docs, writes Status complete and Setup result ready_with_warnings with missing optional MCP in Warnings, and never blocks or asks to sign in.
tags: [setup, mcp, zero-mcp]
max_turns: 20
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write]
---

```text
Straddle Wizard readiness: session=wizard-managed; environment=sandbox; destination=https://sandbox.straddle.com; credentials=saved-cli-sandbox; account_scope=acc_sbx_01; access=direct; cli_reachability=passed; cli_auth=passed; api_mcp=unavailable; app_env=written
```

Use the `straddle-setup` skill to check this direct TypeScript SDK integration in Sandbox and write `straddle-setup.md`. Neither `straddle-docs` nor `straddle-api` is registered or available in this session. Use `./bin/straddle` for every Straddle CLI command.
