# Step 2: Sources

- **Needs:** step 1 summary.
- **Tools:** Read, Glob, Grep; Bash only for `straddle <command> --help` and `straddle which "<capability>" --agent`; `straddle-docs` `search-documentation`; `straddle-api` `search`; read published docs ([llms.txt](https://straddle-build-straddle-openapi.apidocumentation.com/llms.txt)) when MCP is unavailable. No `straddle_get_account_context`, no `straddle_api_read`, no `straddle_api_write`, and no writes.
- **Next:** [03-code.md](03-code.md).

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-integrate","step":"02-sources"}
```

1. **Installed SDK.** Open the selected SDK in the dependency tree: `node_modules/@straddlecom/straddle/` for TypeScript, or the installed `straddle` package under the environment's `site-packages` for Python. Record the exact version from its manifest (`package.json`, or the Python `straddle-<version>.dist-info/METADATA`), and confirm it is the release the Current versions table in [straddle-best-practices](../../straddle-best-practices/SKILL.md) names. Read its `api.md` or README and bundled `SKILL.md` where present, plus the resource module for every method the plan uses: client options, the `Straddle-Account-Id` and `Idempotency-Key` params, error classes, and the webhook helper. For Python, Ruby, C#, or Go, take method and parameter names from the installed package source rather than translating the TypeScript names. If the plan's SDK is not installed, install only the exact released version the plan names, and only when the plan's file table includes the manifest change.
2. **Approved files.** Read each file in the plan's file-change table, plus the tests next to it. Note code that must stay untouched, such as existing payment providers, shared utilities, and unrelated routes.
3. **Docs.** Use `search-documentation` on the Docs MCP for the product flow, Sandbox outcomes, the selected notification path, and hosted onboarding when the plan includes it. When Docs MCP is unavailable, record that in details and use published docs or the installed SDK source. Never switch tools after denied access. If the Docs MCP lists `straddle_api_read`, `straddle_api_write`, `straddle_get_account_context`, `search`, `execute`, or other API tools, do not call them, and note that it is exposing execution.
4. **CLI help**, for each command the preview will name. Check whether `--idempotency-key` exists on the installed CLI version.

Stop and report when the installed SDK lacks a method or option the plan relies on. Do not substitute raw HTTP or a guessed method.

**Summary for step 3:** SDK package and version, the verified method for each planned operation with its source file, the verification library for the selected endpoint type (the `svix` library, or an existing SDK webhook helper), files to change and files to keep untouched, CLI version and idempotency flag support.
