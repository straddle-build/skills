# Step 4: Docs MCP and API MCP

Print this marker once now, before any tool call, including ToolSearch or reading the next step:

```text
STRADDLE_PROGRESS {"skill":"straddle-setup","step":"04-mcp"}
```

- **Needs:** step 3 summary.
- **Tools:** the `straddle-docs` and `straddle-api` MCP tools named below, and nothing else from those servers.
- **Next:** [05-report.md](05-report.md).

Check the two servers separately and report them as separate rows. One working does not imply the other.

## Docs MCP (`straddle-docs`)

1. Record whether the server is registered and which tools it lists.
2. Run one `search-documentation` query, such as `webhook signature verification`. A relevant result is `passed`.
3. The Docs MCP must be search-only. If it lists `straddle_api_read`, `straddle_api_write`, `straddle_get_account_context`, `search`, `execute`, or any other API tool, report it as a **warning: Docs MCP exposes API execution tools**, do not call them, and continue. The hosted server publishes that tool list, so re-registering the client does not change it and the connect-mcp guide has no fix for it. The only next action is to leave those tools unused.

## API MCP (`straddle-api`)

1. Record whether the server is registered and which tools it lists. Registration and tool discovery are **discovery**, not verification. A registered server may not have completed OAuth sign-in or may have no bearer key configured, which the listing cannot show.
2. Run `search` (for example with `question: "list accounts"`). It reads the specification and sends no Straddle API request. Report `discovery: passed` when it returns operation details.
3. **Authenticated verification** confirms the connection with one read-only call:
   - If step 3 found no local key and the developer hasn't said how the client authenticates, ask: "Is your client signed in to `straddle-api` with OAuth?" Ask only about sign-in, never for a key or token value. A yes selects the OAuth branch; it is not permission to make a request. With a no or no answer, make no authenticated call or offer. Record the missing prerequisite and finish the report in this turn.
   - **OAuth-connected client (no local `STRADDLE_API_KEY` needed for MCP).** The hosted API MCP uses keyless OAuth by default, where the developer picks Sandbox or Production on the Clerk consent page. When the developer confirms their client is connected to `straddle-api` via OAuth and discovery passed, `straddle_get_account_context` verifies the OAuth connection and reports the bound environment (`sandbox` or `production`), read/write policy, and accessible accounts. If the developer already asked to verify their OAuth connection in this turn, run `straddle_get_account_context` now; otherwise open the offer with one plain sentence (for example "API MCP discovery passed, so I can call `straddle_get_account_context` to verify your OAuth connection and check which environment it's bound to.") and run it only after they say yes (or report `authenticated: not run (declined)` if they decline). Never tell an OAuth-connected developer to set or paste an API key for MCP.
   - **Header-auth client or unconfirmed OAuth.** Offer `straddle_get_account_context` or `straddle_api_read` (`GET /v1/accounts` against Sandbox, with no `Straddle-Account-Id`) only when all of these hold:
     - step 3 recorded the key as present and the environment as explicitly selected and exactly `https://sandbox.straddle.com`
     - the API MCP is registered and discovery passed
     - the target environment is Sandbox

     If any prerequisite fails and the developer has not confirmed OAuth sign-in, do not offer or run either tool, even if the developer asks, and report `authenticated: not run (prerequisite failed: <which>)`. When they hold, open the offer with one plain sentence that says what you're offering, before any table or list, for example "API MCP discovery passed, so I can make one Sandbox read through it: `GET /v1/accounts` via `straddle_api_read`." Then, only after the developer says yes, call `straddle_get_account_context` or `straddle_api_read` for `GET /v1/accounts`. Never call `straddle_api_write` or any other write operation in Setup.
4. Report `authenticated: passed (OAuth, bound to <environment>)`, `authenticated: passed`, `authenticated: failed (<status>)`, or `authenticated: not run (<reason>)`. A 401 means the client has not completed OAuth sign-in, has an expired OAuth session, or (for header-auth setups) sent a missing, wrong, or wrong-environment bearer key. Never print a header, token, or key.

If a server is not registered, say so and point to the published setup guide, `https://straddle-build-straddle-openapi.apidocumentation.com/connect-mcp`, which covers OAuth sign-in and the Direct Bearer fallback. Do not register or configure it yourself.

**Summary for step 5:** for each server, registration, tools listed, discovery result, authenticated result and bound environment (API MCP only), and any Docs MCP execution-tool warning.
