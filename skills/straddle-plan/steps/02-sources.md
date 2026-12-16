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
2. **Installed SDK.** Check the project's manifest and lockfile first. If neither declares the selected SDK, stop there. Otherwise, inspect only that dependency's source inside the repository, such as `./node_modules/@straddlecom/straddle/`, a local Python virtual environment, or a vendored Go or Ruby package. Never search outside the current repository or follow links to external packages. This excludes the Go module cache, user gem and NuGet stores, and external virtual environments. If source is unavailable, use the pinned version, or name the release to add from [Current versions](../../straddle-best-practices/SKILL.md#current-versions) for a missing dependency. Mark each unverified method `verify after install`. If local source is available, confirm its version from package metadata. Read its `api.md`, README, or generated skill for method names, client and account options, idempotency, and webhook helpers. The Python wheel includes the README in its `METADATA` description.
3. **Straddle docs.** Use `search-documentation` on the Docs MCP for the product flow, sandbox outcomes, and the selected notification path. Use `search` for request fields you cannot find in the SDK. These send no Straddle request.
4. **CLI help**, when the CLI is installed: `straddle which "<capability>" --agent` and `straddle <command> --help`, for sandbox helpers the plan will use later.

Do not copy method names, fields, or versions from memory. Anything you could not confirm goes into the plan as unresolved.

**Summary for step 3:** SDK package and exact version, the method for each planned operation with its source file, the verification library from [receiving-webhooks.md](../../straddle-best-practices/references/receiving-webhooks.md#verification-library) (the `svix` library, or an existing SDK webhook helper), repository files that will change, and the test command.
