# Step 2: Sources

- **Needs:** step 1 summary, and the Decisions log in `straddle-integration-plan.md`.
- **Tools:** Read, Glob, Grep scoped to the current repository and skill references; Bash only for `straddle which "<capability>" --agent` and `straddle <command> --help`; `straddle-docs` `search-documentation`; `straddle-api` `search`. No `straddle_get_account_context`, `straddle_api_read`, or `straddle_api_write`. No writes. Never use Bash, `find`, Glob, Grep, or Read to search outside the current repository.
- **Next:** [03-write-plan.md](03-write-plan.md).

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-plan","step":"02-sources"}
```

Step 1 read enough to ask nothing the repository answers. Now read what the plan must cite, in this order, and record where each fact came from.

1. **Repository.** What step 1 didn't read of the agent instructions, manifests, lockfiles, entry points, routes or handlers where payments belong, existing provider code, and tests. Find the test command.
2. **Installed SDK.** Check the project's manifest and lockfile first. Never search outside the current repository or follow links to external packages.
   - If neither declares the SDK, stop looking. Name the package and release to add from [Current versions](../../straddle-best-practices/SKILL.md#current-versions). Say it's not installed.
   - For a declared dependency, check only its source in this repository, such as `./node_modules/@straddlecom/straddle/`, a local virtual environment, or a vendored package. Confirm the installed version from its metadata. Check `api.md`, the README, or the generated skill for method names, options, and webhook helpers. A Python wheel may carry its README in `METADATA`.
   - If the local version conflicts with the lockfile, record both versions and flag the mismatch. If the source is missing or outside the repository, report the pin or declared range without claiming it's installed. In either case, use the API operation ID and write `SDK method: verify after install` for each operation. Integrate must confirm the version and methods before writing code.
3. **Straddle docs.** Use `search-documentation` on the Docs MCP for the product flow, sandbox outcomes, and the selected notification path. Use `search` for request fields you cannot find in the SDK. These send no Straddle request.
4. **CLI help.** Only if Setup or the developer confirmed the CLI is installed, use `straddle which "<capability>" --agent` and `straddle <command> --help` for Sandbox helpers. Run each command on its own, with no pipes or redirects. Otherwise skip this step and plan SDK calls.

Do not copy method names, fields, or versions from memory. Anything you could not confirm goes into the plan as unresolved.

**Summary for step 3:** SDK package and version, each API operation with its verified SDK method and source file or `verify after install`, the verification library from [receiving-webhooks.md](../../straddle-best-practices/references/receiving-webhooks.md#verification-library), repository files that will change, and the test command.
