# Run the app locally

```text
STRADDLE_PROGRESS {"skill":"straddle-quickstart","step":"04-run"}
```

- **Needs:** the example source and its start command.
- **Tools:** Read the example. Start its local process and make a read-only local HTTP request. No Sandbox writes.
- **Next:** [Hand off the example](05-handoff.md).

Start the app from the example folder on a free loopback port. Don't stop another process to free a port. Confirm the process stays up, its startup configuration checks pass, and the exact local URL serves the expected first screen. Don't submit a form to check readiness.

Give the developer the exact URL, the command to start it again, and the first action in their own terms, such as "Open the repair ticket and choose Preview deposit." Tell them where to see the app state, the Sandbox result, and what's pending. Leave the app running for them if the session permits. If it won't stay running, say so.

Let the developer drive the flow. Never open a browser or run a walkthrough without explicit permission. Browser permission doesn't approve a Sandbox write. If startup fails, explain the real error without secrets, give the next fix, and report what you couldn't verify. Never claim a successful payment from a readiness check.
