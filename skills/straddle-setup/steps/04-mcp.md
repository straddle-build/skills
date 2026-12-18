# Step 4: Docs MCP and API MCP

Print this marker once now, before any tool call, including ToolSearch or reading the next step:

```text
STRADDLE_PROGRESS {"skill":"straddle-setup","step":"04-mcp"}
```

- **Needs:** step 3 summary.
- **Tools:** Only the `straddle-docs` and `straddle-api` MCP tools named below. For managed stdio use the isolated API server for this run (`straddle-api-managed` on OMP), not a second OAuth connection.
- **Next:** [05-report.md](05-report.md).

If step 3 found a conflict, invalid key, or `401`, make no calls, including discovery. Record both servers as `not run` with the reason and go to step 5. In `session=existing-session`, check only the connections the task needs. Setup itself checks overall readiness, including both servers.

Check the two servers separately and report them as separate rows. One working does not imply the other.

## Docs MCP (`straddle-docs`)

1. Record whether the server is registered and which tools it lists.
2. Run one `search-documentation` query, such as `webhook signature verification`. A relevant result is `passed`.
3. The Docs MCP must be search-only. If it lists `straddle_api_read`, `straddle_api_write`, `straddle_get_account_context`, `search`, `execute`, or any other API tool, report it as a **warning: Docs MCP exposes API execution tools**, do not call them, and continue. The hosted server publishes that tool list, so re-registering the client does not change it and the connect-mcp guide has no fix for it. The only next action is to leave those tools unused.

## API MCP (`straddle-api`)

1. Record whether the server is registered and which tools it lists. Registration and tool discovery are **discovery**, not verification. A registered server may not have completed OAuth sign-in or may have no bearer key configured, which the listing cannot show.
2. Run `search` (for example with `question: "list accounts"`). It reads the specification and sends no Straddle API request. Report `discovery: passed` when it returns operation details.
3. **Authenticated verification** confirms the connection with one read-only call (or reuses a matching Wizard-verified result):
   - **Wizard-managed stdio MCP (`session=wizard-managed`):**
     - If step 3 invalidated `api_mcp=managed-stdio-verified` without a conflict, follow the `api_mcp=managed-stdio-configured` path below, not the reuse path. First confirm that this session still has the managed server for the current saved Sandbox login and scope. If not, report `authenticated: not run` and name the missing prerequisite.
     - **`api_mcp=managed-stdio-verified` with matching scope:** Wizard already verified an authenticated read through `straddle mcp stdio` (`https://mcp.straddle.com/mcp`) for the same Sandbox key, environment, and account. Reuse it as `authenticated: passed (verified by Wizard, managed stdio, bound to sandbox)` without another `straddle_get_account_context` call, approval, OAuth login, key, or shell export.
     - **`api_mcp=managed-stdio-configured`:** registration isn't verification. Don't ask for OAuth login, another key, or a shell export. If discovery passed and the task needs API MCP, offer one read-only `straddle_get_account_context` call. Run it after an explicit yes or if the developer already asked to verify this connection in this turn. Require `environment: sandbox`. Compare any returned account evidence with the intended account, not a platform ID. Don't infer a mismatch from a partial page or select the first account. Stop on a contradictory environment or account, report the failed check, and invalidate the stale results including `app_env`. If scope can't be established, report it as unverified. Only a successful check for this scope counts as passed.
     - **`api_mcp=oauth-default`:** use the standalone OAuth branch below. **`api_mcp=unavailable` or `not-run`:** don't assume a managed server. If the client supports standalone OAuth (such as Cursor), follow the OAuth branch below. Otherwise report the missing connection and offer a supported CLI action where applicable. Never ask for a key in chat.
   - **Use existing session (`session=existing-session`):** never assume the running agent inherited Wizard's managed MCP configuration, environment variables, or `PATH`. Check API MCP only if the current task needs it (don't require CLI, local app env file, and hosted API MCP for unrelated tasks). If the existing client cannot safely use managed MCP, offer a supported CLI action or starting a new Wizard-managed session when applicable, and never ask for a key in chat.
   - **Standalone run (no `Straddle Wizard readiness:` line) or OAuth branch:**
     - If step 3 found no local key and the developer hasn't said how the client authenticates, ask: "Is your client signed in to `straddle-api` with OAuth?" Ask only about sign-in, never for a key or token value. A yes selects the OAuth branch; it is not permission to make a request. With a no or no answer, make no authenticated call or offer. Record the missing prerequisite and finish the report in this turn.
     - **OAuth-connected client (no local `STRADDLE_API_KEY` needed for MCP).** The hosted API MCP uses keyless OAuth by default, where the developer picks Sandbox or Production on the Clerk consent page. When the developer confirms their client is connected to `straddle-api` via OAuth and discovery passed, `straddle_get_account_context` verifies the OAuth connection and reports the bound environment (`sandbox` or `production`), read/write policy, and accessible accounts. If the developer already asked to verify their OAuth connection in this turn, run `straddle_get_account_context` now; otherwise open the offer with one plain sentence (for example "API MCP discovery passed, so I can call `straddle_get_account_context` to verify your OAuth connection and check which environment it's bound to.") and run it only after they say yes (or report `authenticated: not run (declined)` if they decline). Never tell an OAuth-connected developer to set or paste an API key for MCP.
     - **Header-auth client or unconfirmed OAuth.** Offer `straddle_get_account_context` or `straddle_api_read` (`GET /v1/accounts` against Sandbox, with no `Straddle-Account-Id`) only when all of these hold:
       - step 3 recorded the key as present and the environment as explicitly selected and exactly `https://sandbox.straddle.com` with no offline conflict
       - the API MCP is registered and discovery passed
       - the target environment is Sandbox

       If any prerequisite fails and the developer has not confirmed OAuth sign-in, do not offer or run either tool, even if the developer asks, and report `authenticated: not run (prerequisite failed: <which>)`. When they hold, open the offer with one plain sentence that says what you're offering, before any table or list, for example "API MCP discovery passed, so I can make one Sandbox read through it: `GET /v1/accounts` via `straddle_api_read`." Then, only after the developer says yes, call `straddle_get_account_context` or `straddle_api_read` for `GET /v1/accounts`. Never call `straddle_api_write` or any other write operation in Setup.
4. Report `authenticated: passed (verified by Wizard, managed stdio, bound to sandbox)`, `authenticated: passed (managed stdio, bound to sandbox)`, `authenticated: passed (OAuth, bound to <environment>)`, `authenticated: passed`, `authenticated: failed (<status>)`, or `authenticated: not run (<reason>)`. A `401` doesn't identify the cause. Stop on a conflict, invalid key, or `401`, keep the plan, and retry only the affected step after correction. Don't carry forward stale managed checks or `app_env`. Never print a header, token, or key.

If a server is not registered in a standalone run (or when managed MCP is unavailable), say so and point to the published setup guide, `https://straddle-build-straddle-openapi.apidocumentation.com/connect-mcp`, which covers OAuth sign-in and the Direct Bearer fallback, or offer a supported CLI action or a new Wizard-managed session when applicable. Do not register or configure it yourself.

**Summary for step 5:** for each server, registration, tools listed, discovery result, authenticated result (distinguishing verified by Wizard vs. executed by Setup) and bound environment (API MCP only), and any Docs MCP execution-tool warning.
