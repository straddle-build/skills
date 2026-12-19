# Build the editable app

```text
STRADDLE_PROGRESS {"skill":"straddle-quickstart","step":"03-build"}
```

- **Needs:** one payment flow and the folder and configuration checks from step 1.
- **Tools:** Read, write, and edit the example. Use the shell for local dependencies and checks. Consult public Docs MCP or published docs ([llms.txt](https://straddle-build-straddle-openapi.apidocumentation.com/llms.txt)) and the installed SDK. No remote writes during setup or checks.
- **Next:** [Run the app](04-run.md), or [hand off the blocker](05-handoff.md) if the build can't continue.

Read [App shape](../references/app-shape.md) and the relevant product references in [Best Practices](../../straddle-best-practices/SKILL.md). Build a small app with editable source, a local server, and a repeatable start command. Use the released SDK and real Straddle Sandbox APIs. Check signatures, parameters, and return types against the installed version. Don't substitute canned responses, fake callbacks, or a static walkthrough.

1. Build the developer's screen around their task. Mark it **Sandbox only. Not production-ready.** Use fictional data. Show app state, Straddle Sandbox state, and pending items separately.
2. Keep the API key on the server. Check [credentials](../../straddle-best-practices/references/environments-and-credentials.md) and enforce [account scope](../../straddle-best-practices/references/account-scope.md) per operation. Never accept an account header, paykey token, or final payment amount from the browser as authority.
3. Implement the [preview and approval rules](../../straddle-best-practices/references/writes-and-approval.md) in the server and UI. Bind each explicit approval to the exact payload hash and target. Require a new preview for any change. Use stable external IDs and idempotency keys for creates.
4. Handle [notifications](../../straddle-best-practices/references/notifications.md) and explain real errors. Show what failed, what actually changed, and what to try next. Don't invent success or replace a missing event with a timer.
5. Check locally that a missing, changed, or reused approval can't send a request. Confirm the browser bundle and logs contain no secrets. Leave the first payment to the developer. Don't automate a browser walkthrough.
