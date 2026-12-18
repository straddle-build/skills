# Step 3: CLI, key presence, and runtime context

- **Needs:** step 2 summary.
- **Tools:** Bash for the commands in the allowlist below only. If you cannot run commands, ask the developer to run the offline commands and paste the output.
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
straddle auth status --agent
straddle agent-context
printenv STRADDLE_ENVIRONMENT
printenv STRADDLE_BASE_URL
```

Network phase, only under "Network checks" below (use `straddle doctor --verify-auth --agent` only when listed in the installed CLI's `straddle doctor --help`):

```bash
straddle doctor --agent --data-source live
straddle accounts list --agent --data-source live
```

Run nothing else. Never print `STRADDLE_API_KEY` or any other secret variable. If `command -v straddle` finds nothing, skip the rest of this step and record the CLI as missing. If a command is not in the installed CLI's `--help`, record its result as unknown.

## Key presence: `straddle auth status --agent`

`auth status` checks local CLI configuration without sending a request. The CLI can use `STRADDLE_API_KEY` or a saved key; SDKs and app code use `STRADDLE_API_KEY` from the process environment or an approved gitignored local env file. If there are no credentials, record the blocker below for SDK and CLI use and skip both CLI network checks. Step 4 checks API MCP authentication separately. A missing local key does not block an OAuth API MCP connection.

In a `session=wizard-managed` run where `straddle auth status --agent` reports saved CLI Sandbox credentials (`credentials=saved-cli-sandbox`) and the handoff reports `app_env=written` or `app_env=already-set` (from approved host-side `straddle auth write-env` or existing app config), both CLI and local app credential paths are satisfied without exporting `STRADDLE_API_KEY` in the agent's shell. Never ask for a shell export or another key in that case. When only a saved CLI login exists and `app_env` is `skipped` or unset (with no `STRADDLE_API_KEY` in the shell), CLI checks can run while local app/SDK env remains a warning until configured.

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
| `error` | Blocking. Quote it. |
| `runtime_context` absent | The CLI predates v1.0.3, which also means its creates cannot send `--idempotency-key`. Warning. Take integration type and acting account from the developer and label them developer-stated. |

## Explicit environment

The environment is explicitly selected only when one of these holds:

- `printenv STRADDLE_ENVIRONMENT` prints `sandbox`, or `printenv STRADDLE_BASE_URL` prints `https://sandbox.straddle.com` (an unset variable prints nothing and exits 1)
- the developer confirms in this run that the target is Sandbox, and `runtime_context.environment` is `https://sandbox.straddle.com` (label it developer-confirmed)
- `Straddle Wizard readiness:` carries `session=wizard-managed`, `environment=sandbox`, and `destination=https://sandbox.straddle.com`, `runtime_context.environment` is `https://sandbox.straddle.com`, and neither `STRADDLE_ENVIRONMENT` nor `STRADDLE_BASE_URL` conflicts (label it Wizard-confirmed)

A resolved default with no confirmation is a **Blocking configuration failure: environment not explicitly selected (`STRADDLE_ENVIRONMENT` is not set).** Any environment other than `https://sandbox.straddle.com` is a **Blocking configuration failure: environment is not Sandbox (`STRADDLE_ENVIRONMENT` must be `sandbox`).** Integration proofs run in Sandbox.

## Conflicts (stop before any network call)

Verify destination (`https://sandbox.straddle.com`), credentials (present, Sandbox-scoped, never a Production key such as `sk_live_` or `credentials=saved-cli-production` in Sandbox, no shell and CLI mismatch), and account scope offline before any network check. Stop immediately and record a blocking conflict when any of these holds:

- conflicting hosts or environments (for example `STRADDLE_ENVIRONMENT` disagrees with `STRADDLE_BASE_URL`, shell environment disagrees with CLI `runtime_context.environment`, or the handoff's `environment`/`destination` disagrees with current offline checks)
- conflicting accounts (`acting_account` or `account_scope` disagrees with the handoff or developer-stated account)
- a Production key in a Sandbox run

On a conflict, send zero network requests, keep any existing draft or plan intact, and report only the affected step to fix and retry after correction.

## Network checks

`straddle doctor` sends `GET /` to the resolved host, with the key header when one is configured, before it reports anything. `straddle accounts list` is a permitted authenticated read that sends no `Straddle-Account-Id`. Neither is part of the offline preflight.

Offer or run CLI network checks only when every prerequisite holds:

- the CLI is present
- `auth status` reports the key as present (Sandbox-scoped)
- the environment is explicitly selected and is `https://sandbox.straddle.com`
- `runtime_context.error` is absent and no offline conflict exists

If any prerequisite fails or a conflict exists, do not offer or run any network command, even if the developer asks, and don't promise them for after the fix. Report both as `not run (prerequisite failed: <which>)`. Step 5's report then names what the developer fixes, and offers nothing more.

### Selective reuse with `Straddle Wizard readiness:`

When `session=wizard-managed` is present, compare the offline checks above against the handoff's `environment`, `destination`, `credentials` source category (`saved-cli-sandbox` or `env-var`), and `account_scope`:

- **Scope matches:** reuse `cli_reachability=passed` as `passed (verified by Wizard)` and `cli_auth=passed` as `passed (verified by Wizard)` without repeating those commands or asking permission again. Only check items that are missing, `failed`, or `not-run`. Never treat `failed` or `not-run` as `passed`, and never treat `cli_reachability=passed` as authenticated verification.
- **Scope changed or conflicted:** if the account, credential source category, or environment changed since the handoff, invalidate all cached Wizard checks (`cli_reachability`, `cli_auth`, and in step 4 `api_mcp`) so nothing stale is reused. Stop if there is a conflict; otherwise run fresh checks only for the needed unverified items once prerequisites hold.
- **Existing session (`session=existing-session`):** never assume inherited environment variables, `PATH`, or managed MCP from Wizard. Run only the checks the current task needs; don't require all three of CLI, local app env file, and hosted API MCP for unrelated tasks.

Only when every prerequisite holds and a CLI check still needs to run (not already reused from a matching `session=wizard-managed` handoff), open the offer with one plain sentence that says what you're offering, before any table or list, for example "The CLI, key, and Sandbox environment are set, so I can run the remaining Sandbox CLI read next." Tell the developer each command sends a request to Sandbox, and run it only after they say yes; report `not run (declined)` otherwise.

- **`doctor` (reachability only):** `api` reachable is `passed`. `api` unreachable is blocking. Its `credentials` field says `present, not verified`, which is not authenticated verification.
- **`accounts list` (or `doctor --verify-auth` when supported):** accounts returned (or auth verified) is `passed`. A `401` (revoked or invalid key) or `403` is `failed`, which is blocking; keep any draft or plan and retry only the affected step after the developer corrects the key. For a platform, `accounts list` also shows whether at least two Sandbox accounts exist for the A/B fixture.

Never report either check as passed unless it ran in this run (either verified by Wizard with matching current offline scope, or executed by Setup).

**Summary for step 4:** CLI version or missing, key presence and source category, `app_env` status when present, environment and selection source (env var, developer-confirmed, or Wizard-confirmed), whether offline scope matched or invalidated the Wizard handoff, any conflicts, integration type and its source, acting account, whether network prerequisites held, reachability and authenticated check results (`passed` with Wizard or Setup attribution, `failed`, or `not run` with reason), and Sandbox account count when known.
