# Step 3: CLI, key presence, and runtime context

- **Needs:** step 2 summary.
- **Tools:** Bash for the commands in the allowlist below only. If you cannot run commands, ask the developer for just the offline fields below, never raw config paths or credentials.
- **Next:** [04-mcp.md](04-mcp.md).

Print this once, right after reading this file and before any other tool call or the next step file, even when the developer already pasted the command output and you run no command:

```text
STRADDLE_PROGRESS {"skill":"straddle-setup","step":"03-cli-and-context"}
```

Establish the key, environment, and context offline first. Nothing in the offline phase sends a request. Network checks come only after every prerequisite holds.

## Command allowlist

Offline phase, in this order. A non-zero exit from `auth status` is a finding, not a reason to stop the offline phase:

```bash
command -v straddle
straddle --version
straddle auth status --agent --select authenticated,verified,source,environment,workspace.account_id,workspace.platform_id,workspace.organization_id,workspace.workspace_type
straddle agent-context
printenv STRADDLE_ENVIRONMENT
printenv STRADDLE_BASE_URL
```

Network phase, only under "Network checks" below. Use at most one of the two list commands. Don't use `doctor --verify-auth`: after a Sandbox `401` it sends the key to `https://production.straddle.com`.

```bash
straddle doctor --agent --data-source live --no-cache --select api
straddle accounts list --agent --data-source live --no-cache --select id
straddle customers list --agent --data-source live --no-cache --page-size 1 --select id
```

Run nothing else. Never print `STRADDLE_API_KEY` or any other secret variable. If `command -v straddle` finds nothing, record the CLI as missing. Still check the two non-secret variables for conflicts. If the installed CLI doesn't support a command or its output filters, record the result as unknown rather than returning unfiltered output.

## Key presence: `straddle auth status --agent`

`auth status` checks local CLI configuration without sending a request. The CLI can use `STRADDLE_API_KEY` or a saved key; SDKs and app code use `STRADDLE_API_KEY` from the process environment or an approved gitignored local env file. If there are no credentials, record the blocker below for SDK and CLI use and skip both CLI network checks. Step 4 checks API MCP authentication separately. A missing local key does not block an OAuth API MCP connection for a supported account read, and neither a saved CLI key nor a list of MCP tools proves the MCP connection works for the selected account. If the next step runs the developer's app, offer to configure the project's gitignored Sandbox env file then with separate approval; never report OAuth as SDK access.

A saved CLI login alone doesn't configure the app. Only after matching the current `session=wizard-managed` scope below may you count `app_env=written` or `app_env=already-set` from approved host-side `straddle auth write-env` or existing app config. Don't ask for a shell export or another key then. With only a saved login and no confirmed app environment, record a warning if the server needs it.

| Output | Result |
| --- | --- |
| `authenticated: true` | Key present, `verified: false`. Report the source only as its category (`env:STRADDLE_API_KEY` or saved CLI credentials). Never copy the `config` path or any value. |
| `authenticated: false`, or a non-zero exit with `no credentials configured` | **Blocking configuration failure: no API key (`STRADDLE_API_KEY` is not set).** |

## Context: `straddle agent-context`

It sends no request and does not open the local store. Read only its `runtime_context`.

| Field | Result |
| --- | --- |
| `environment` | The URL the CLI would use. It resolves to `https://sandbox.straddle.com` by default when nothing is set, so it does not prove the developer selected an environment. |
| `integration_type` | `account` (direct), `saas`, or `marketplace`. `null` is unknown: ask the developer, and do not infer it from the code. |
| `acting_account` | Required for SaaS customer, paykey, and Bridge creation, and for SaaS and marketplace charge and payout creation. `null` on a platform is a warning for Setup and a blocker for Integrate. |
| `error` | Blocking. Report only the cause, without credentials or file paths. |
| `runtime_context` absent | The CLI predates v1.0.3, which also means its creates cannot send `--idempotency-key`. Warning. Take integration type and acting account from the developer and label them developer-stated. |

## Explicit environment

The environment is explicitly selected only when one of these holds:

- `printenv STRADDLE_ENVIRONMENT` prints `sandbox`, or `printenv STRADDLE_BASE_URL` prints `https://sandbox.straddle.com` (an unset variable prints nothing and exits 1)
- the developer confirms in this run that the target is Sandbox, and `runtime_context.environment` is `https://sandbox.straddle.com` (label it developer-confirmed)
- `Straddle Wizard readiness:` carries `session=wizard-managed`, `environment=sandbox`, and `destination=https://sandbox.straddle.com`, `runtime_context.environment` is `https://sandbox.straddle.com`, and neither `STRADDLE_ENVIRONMENT` nor `STRADDLE_BASE_URL` conflicts (label it Wizard-confirmed)

A resolved default with no confirmation is a **Blocking configuration failure: environment not explicitly selected (`STRADDLE_ENVIRONMENT` is not set).** Any environment other than `https://sandbox.straddle.com` is a **Blocking configuration failure: environment is not Sandbox (`STRADDLE_ENVIRONMENT` must be `sandbox`).** Integration proofs run in Sandbox.

## Conflicts (stop before any network call)

Verify destination (`https://sandbox.straddle.com`), credential source and environment, and account scope offline. Use the [offline scope rules](../../straddle-best-practices/references/wizard-program.md#match-the-offline-scope). For a direct account compare `account_scope` with `workspace.account_id` from `straddle auth status --agent`. `acting_account: null` is expected and is not a conflict. For a platform, distinguish the workspace ID from the selected embedded account. Stop immediately and record a blocking conflict for:

- conflicting hosts or environments (for example `STRADDLE_ENVIRONMENT` disagrees with `STRADDLE_BASE_URL`, shell environment disagrees with CLI `runtime_context.environment`, or the handoff's `environment`/`destination` disagrees with current offline checks)
- conflicting accounts (different IDs for the same scope, a selected `acting_account` that disagrees with the intended embedded account, or incompatible direct and platform access)
- a Production key in a Sandbox run (`credentials=saved-cli-production`, a CLI mismatch error, or a developer-reported `sk_live_` key). Never inspect the key to check its prefix.

On a conflict, invalidate the handoff as described below. Send zero network requests, including MCP discovery. Keep any existing draft or plan intact and report only the affected step to fix and retry after correction.

## Network checks

`straddle doctor` sends `GET /` to the resolved host with the configured credential. The authenticated check is a separate live, uncached Sandbox read without `Straddle-Account-Id`. Use `straddle accounts list` for a platform or `straddle customers list` for a direct account, which can't list accounts. Request only IDs and don't include customer data in the report.

Offer or run CLI network checks only when every prerequisite holds:

- the CLI is present
- `auth status` reports the key as present (Sandbox-scoped)
- the environment is explicitly selected and is `https://sandbox.straddle.com`
- the intended account or workspace scope and integration type are established, `runtime_context.error` is absent, and no offline conflict exists

If any prerequisite fails or a conflict exists, do not offer or run any network command, even if the developer asks, and don't promise them for after the fix. Report both as `not run (prerequisite failed: <which>)`. Step 5's report then names what the developer fixes, and offers nothing more.

### Selective reuse with `Straddle Wizard readiness:`

Only `session=wizard-managed` can supply reusable results. Compare the offline checks with the handoff's `environment`, `destination`, `credentials` category (`saved-cli-sandbox` or `env-var`), `access`, and `account_scope`:

- **Scope matches:** reuse `cli_reachability=passed` as `passed (verified by Wizard)` and `cli_auth=passed` as `passed (verified by Wizard)` without repeating those commands or asking permission again. Only check items that are missing, `failed`, or `not-run`. Never treat `failed` or `not-run` as `passed`, and never treat `cli_reachability=passed` as authenticated verification.
- **Scope changed, conflicted, or couldn't be matched:** invalidate all cached Wizard checks (`cli_reachability`, `cli_auth`, `api_mcp`, and `app_env`). This includes a reported key replacement even in the same saved slot. Report local app env as `unknown` until independently confirmed for the current scope. Never open the file. Stop on conflict. Otherwise establish any missing scope offline, then check only the unverified items the task needs.
- **Existing session (`session=existing-session`):** never assume inherited environment variables, `PATH`, or managed MCP from Wizard. Run only the checks the current task needs; don't require all three of CLI, local app env file, and hosted API MCP for unrelated tasks.

For each remaining CLI check whose prerequisites hold, name the exact read and Sandbox host in one plain sentence. Run it only with the developer's explicit approval in this turn. Don't ask again for a read they already approved. Record `not run (declined)` if they decline. Approval for one read doesn't cover another.

- **Reachability:** `doctor` reporting `api` reachable is `passed`. Unreachable is blocking. Neither exit 0 nor reachability verifies authentication. If the check reports a `401`, `403`, or scope conflict, apply the stop rules below before attempting the authenticated read.
- **Authentication:** a successful list read, even an empty list, is `passed`. For a platform, note whether the result shows at least two Sandbox accounts for the A/B fixture. Distinguish failures cleanly: a `403` or permission failure is **denied access** (blocking; stop and never route around a denial through another tool or relax an approval), a `401` or invalid key is a revoked or invalid credential (stop all further requests, invalidate cached results including `app_env`, keep the draft or plan, and retry only the affected step after correction), an account conflict is **mismatched account**, and a non-Sandbox or conflicting host is **unsafe environment**. Never try the other host or switch commands on failure.

Never report either check as passed unless it ran in this run (either verified by Wizard with matching current offline scope, or executed by Setup).

**Summary for step 4:** CLI version or missing, key presence and source category, `app_env` status when present, environment and selection source (env var, developer-confirmed, or Wizard-confirmed), whether offline scope matched or invalidated the Wizard handoff, any conflicts, integration type and its source, acting account, whether network prerequisites held, reachability and authenticated check results (`passed` with Wizard or Setup attribution, `failed`, or `not run` with reason), and Sandbox account count when known.
