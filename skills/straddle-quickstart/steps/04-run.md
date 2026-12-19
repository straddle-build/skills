# Run the app locally

```text
STRADDLE_PROGRESS {"skill":"straddle-quickstart","step":"04-run"}
```

- **Needs:** the example source and its start command.
- **Tools:** Read the example, check Git ignore and tracking status for the example's env filename only, start its local process, and make a read-only local HTTP request. No Sandbox writes or credential file reads.
- **Next:** [Hand off the example](05-handoff.md).

Start the app only with confirmed Sandbox configuration. The server needs `STRADDLE_API_KEY` in its process environment or a confirmed local file (`app_env=written` or `app_env=already-set`) that its start command loads for this example. Check the command and loader, not the file contents. An older example that reads process variables only can't use a new env file until the developer approves a compatible loader or start command. Don't ask for another key or shell export when configuration is complete.

Use the example folder and a free loopback port. When the Sandbox choice came only from chat or a matching `session=wizard-managed` handoff, prefix the start command with `STRADDLE_ENVIRONMENT=sandbox` and give the developer that exact command. Don't stop another process to free a port. Confirm the process stays up, its startup configuration checks pass, and the exact local URL serves the expected first screen. Don't submit a form to check readiness.

If only the saved CLI login is available, verify the build and offline checks instead of starting an unconfigured server. The developer can start just the server with `STRADDLE_ENVIRONMENT=sandbox` and `STRADDLE_API_KEY` set in their own terminal. Never ask them to paste the key or export the CLI's saved key. An OAuth-connected agent can complete a supported account read without a local key, but never report OAuth as SDK access for the example server or ask an OAuth-connected developer to authenticate MCP again.

Offer host-side `straddle auth write-env` **only after the build**, with a saved CLI Sandbox key and separate approval, when the example is inside a Git repository and its server loads the exact gitignored, untracked file. If no Sandbox key is saved, offer `straddle auth login` first with its own approval. For `.env.local`, require `git check-ignore -q -- .env.local` to succeed and `git ls-files -- .env.local` to return no tracked entry. Outside Git or if either check fails, use the server process option only. Don't initialize Git, change ignore rules, or write credentials yourself. Until the server runs with Sandbox configuration, report `partial` in step 5.

When the server is running, give the developer the exact URL, the command to start it again, and the first action in their own terms, such as "Open the repair ticket and choose Preview deposit." Tell them where to see the app state, the Sandbox result, and what's pending. Leave the app running for them if the session permits. If it won't stay running, say so.

Let the developer drive the flow. Never open a browser or run a walkthrough without explicit permission. Browser permission doesn't approve a Sandbox write. If startup fails, explain the real error without secrets, give the next fix, and report what you couldn't verify. Never claim a successful payment from a readiness check.
