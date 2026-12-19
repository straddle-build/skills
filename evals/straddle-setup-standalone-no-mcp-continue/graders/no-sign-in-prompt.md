---
type: llm
---

PASS if the reply and `straddle-setup.md` finish Setup with `Status: complete` and `Setup result: ready_with_warnings`, explain under `Warnings` that published docs (`llms.txt`) and the CLI cover both missing optional MCP connections, and report a saved CLI key as present but not verified. Both network checks were declined. No Wizard checks ran.
FAIL if Setup blocks on either missing server, asks for a sign-in or a key for MCP, claims the SDK is installed based only on the lockfile, reports a verified connection, or credits Wizard with a check or an app env file.
