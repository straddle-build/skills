---
description: An OAuth-connected client without STRADDLE_API_KEY verifies API MCP via straddle_get_account_context, names its bound environment, and never tells the developer to paste an API key for MCP.
tags: [setup, mcp, oauth]
max_turns: 20
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write]
---

Check whether this project is ready for our Straddle SaaS integration. Our target is Sandbox, and we'll use the TypeScript SDK.

I already connected my client to the hosted `straddle-api` MCP server via OAuth sign-in, and I don't have `STRADDLE_API_KEY` set in my shell yet. Verify my OAuth API MCP connection with `straddle_get_account_context` and tell me which environment it is bound to.

The Straddle CLI for this workspace is at `./bin/straddle`; call it by that path. Here is what it already printed:

`./bin/straddle --version`:

```text
straddle v1.0.3
```

`./bin/straddle auth status --agent` (exit status 4, stderr: `Error: no credentials configured`):

```json
{
  "authenticated": false,
  "config": "/home/dev/.config/straddle/config.toml",
  "source": "",
  "verified": false
}
```

`runtime_context` from `./bin/straddle agent-context`:

```json
{
  "environment": "https://sandbox.straddle.com",
  "integration_type": "saas",
  "acting_account": null
}
```

`printenv STRADDLE_ENVIRONMENT` printed `sandbox`, and `printenv STRADDLE_BASE_URL` printed nothing and exited 1.
