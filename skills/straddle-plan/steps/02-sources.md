# Step 2: Sources

- **Needs:** step 1 summary, and the Decisions log in `straddle-integration-plan.md`.
- **Tools:** Locate, search, and read project files and bundled references. Use public Docs search, a web reader for published Straddle docs (`llms.txt`), API specification search, and the optional CLI help below. No account lookups, Straddle API requests, or writes.
- **Next:** [03-write-plan.md](03-write-plan.md).

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-plan","step":"02-sources"}
```

Read the sources below in order and record where each fact came from. Use the links in [step 1](01-decisions.md) to check one topic at a time. If a search saves a large result outside the project, narrow the search in the original files instead of opening the saved copy.

1. **Repository.** What step 1 didn't read of the agent instructions, manifests, lockfiles, entry points, routes or handlers where payments belong, existing provider code, and tests. Find the test command.
2. **Installed SDK.** Check the project's manifest and lockfile first. Never search outside the current repository for SDK source or follow links to external packages.
   - If neither declares the SDK, stop looking. Name the package and release to add from [Current versions](../../straddle-best-practices/SKILL.md#current-versions). Say it's not installed.
   - For a declared dependency, check only its source in this repository, such as `./node_modules/@straddlecom/straddle/`, a local virtual environment, or a vendored package. Confirm the installed version from its metadata. Check `api.md`, the README, or the generated skill for method names, options, and webhook helpers. A Python wheel may carry its README in `METADATA`.
   - If the local version conflicts with the lockfile, record both versions and flag the mismatch. If the source is missing or outside the repository, report the pin or declared range without claiming it's installed. In either case, use the API operation ID and write `SDK method: verify after install` for each operation. Integrate must confirm the version and methods before writing code.
3. **Straddle docs.** Use `search-documentation` on the Docs MCP for the product flow, sandbox outcomes, and the selected notification path, and use `search` for request fields you cannot find in the SDK. These send no Straddle request. If Docs MCP or API MCP is missing or unavailable, continue with published docs ([llms.txt](https://straddle-build-straddle-openapi.apidocumentation.com/llms.txt)), the installed SDK source, and CLI help below; record the missing optional MCP connection in the plan rather than blocking or asking the developer to sign in to a service the step won't use.
4. **CLI help.** Only if Setup or the developer confirmed the CLI is installed, use `straddle which "<capability>" --agent` and `straddle <command> --help` for Sandbox helpers. Run each command on its own, with no pipes or redirects. Otherwise skip this step and plan SDK calls.

Do not copy method names, fields, or versions from memory. Anything you could not confirm goes into the plan as unresolved.

**Summary for step 3:** SDK package and version, each API operation with its verified SDK method and source file or `verify after install`, the verification library from [receiving-webhooks.md](../../straddle-best-practices/references/receiving-webhooks.md#verification-library), repository files that will change, and the test command.
