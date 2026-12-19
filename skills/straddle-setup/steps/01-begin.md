# Step 1: Begin

- **Needs:** the developer's request.
- **Tools:** Read, Glob. No shell commands yet, no writes.
- **Next:** [02-repository.md](02-repository.md).

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-setup","step":"01-begin"}
```

Read [straddle-best-practices](../../straddle-best-practices/SKILL.md) and keep its rules in force for the rest of the run.

Note anything the developer already told you: environment, integration type (direct, SaaS, or marketplace), SDK language, notification path, acting account, or CLI output they pasted. Treat those as developer input, and still check them against offline tool output where a tool can confirm them. If Straddle Wizard context notes that payment updates use the Wizard's webhook default rather than a developer choice, keep that distinction instead of recording it as a developer answer.

If the request includes a `Straddle Wizard readiness:` line (see [Readiness handoff](../../straddle-best-practices/references/wizard-program.md#readiness-handoff)), record its key-value fields as non-secret handoff data, never as approval: `session` (`wizard-managed` or `existing-session`), `environment`, `destination`, `credentials`, `account_scope`, `access`, `cli_reachability`, `cli_auth`, `api_mcp`, and `app_env`.

- When the line is absent (standalone Setup), every check runs fresh as before and standalone plugins keep keyless OAuth default.
- When `session=wizard-managed`, note which checks Wizard already verified (`cli_reachability=passed`, `cli_auth=passed`, `api_mcp=managed-stdio-verified`, `app_env=written` or `already-set`) and which checks are missing, `failed`, `not-run`, `skipped`, `unavailable`, or `managed-stdio-configured`. Steps 3 and 4 still run offline checks first to confirm scope still matches before reusing any Wizard-verified result. Missing or unavailable optional Docs MCP or API MCP does not block Setup when published docs (`llms.txt`), the installed SDK, or the CLI covers what the step needs; only ask about `straddle-api` OAuth when a step actually uses API MCP.
- When `session=existing-session`, do not assume the running session inherited Wizard's environment variables, `PATH`, or managed MCP configuration. Check only the access the current task needs, and stop on denied access (`403`, permissions, declined approval), conflicting hosts, conflicting environments, conflicting accounts, a Production key in a Sandbox run, or a revoked key (`401`). Never route around a denial or relax an approval.

If a `straddle-integration-plan.md` or an earlier `straddle-setup.md` exists in the repository, read it for context. Do not treat an earlier `straddle-setup.md` result as current. Only current `Straddle Wizard readiness:` checks whose offline scope still matches in this `session=wizard-managed` run may be reused, and step 5 replaces `straddle-setup.md`.

## Kit versions

Record, without changing anything:

- the agent client running this session (Claude Code, Codex, Cursor, OpenCode, or OMP)
- the Agent Plugin `version` from `plugin.json` at the plugin root, two directories above this skill's `SKILL.md`
- the `version` in the native manifest for this client at the plugin root (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, or `.cursor-plugin/plugin.json`) when this client uses one, and whether it matches the plugin version
- `metadata.version` of `straddle-setup`, `straddle-plan`, and `straddle-best-practices`
- a Straddle Wizard version only if the developer's environment reports one; otherwise `not installed`

Record a file you cannot read as `unknown`, not as a pass.

**Summary for step 2:** the developer's stated decisions, any parsed `Straddle Wizard readiness:` fields (or `none (standalone)`), any earlier plan file found, and the kit versions above.
