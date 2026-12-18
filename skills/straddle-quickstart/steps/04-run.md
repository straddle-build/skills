# Run the app locally

```text
STRADDLE_PROGRESS {"skill":"straddle-quickstart","step":"04-run"}
```

- **Needs:** the example source and its start command.
- **Tools:** Read the example. Start its local process and make a read-only local HTTP request. No Sandbox writes.
- **Next:** [Hand off the example](05-handoff.md).

If step 1 confirmed `STRADDLE_API_KEY` in the server's process environment or an approved gitignored local env file (`app_env=written` or `app_env=already-set` from host-side `straddle auth write-env`) and Sandbox through `STRADDLE_ENVIRONMENT`, `STRADDLE_BASE_URL`, a matching `session=wizard-managed` handoff, or the developer's explicit choice in this run, start the app from the example folder on a free loopback port without asking for a shell export or another key. When the Sandbox choice came only from chat, prefix the start command with `STRADDLE_ENVIRONMENT=sandbox` and give the developer that exact command. Don't stop another process to free a port. Confirm the process stays up, its startup configuration checks pass, and the exact local URL serves the expected first screen. Don't submit a form to check readiness.

If step 1 found only a saved Straddle CLI login without `STRADDLE_API_KEY` in the app server's process environment and without `app_env=written` or `app_env=already-set`, skip the live startup check because the server rightly rejects a missing key at startup. Verify the local build and offline checks instead, give the developer the choice to approve host-side `straddle auth write-env` (separate approval, gitignored env file) or start the server with `STRADDLE_ENVIRONMENT=sandbox` and `STRADDLE_API_KEY` set in their own shell, and report `partial` in step 5 until the server runs with Sandbox config.

When the server is running, give the developer the exact URL, the command to start it again, and the first action in their own terms, such as "Open the repair ticket and choose Preview deposit." Tell them where to see the app state, the Sandbox result, and what's pending. Leave the app running for them if the session permits. If it won't stay running, say so.

Let the developer drive the flow. Never open a browser or run a walkthrough without explicit permission. Browser permission doesn't approve a Sandbox write. If startup fails, explain the real error without secrets, give the next fix, and report what you couldn't verify. Never claim a successful payment from a readiness check.
