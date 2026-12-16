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
2. **Installed SDK.** First check this project's own manifest (`package.json`, `pyproject.toml`, `requirements*.txt`, `Gemfile`, `*.csproj`, `go.mod`) and lockfile to see whether the selected Straddle SDK is already a dependency of this repository. If the SDK is not declared in this project's manifest or lockfile, or is not installed for this project (for example under `./node_modules/@straddlecom/straddle/` or this project's own virtual environment), stop SDK inspection there: name the exact released version to add from [Current versions](../../straddle-best-practices/SKILL.md#current-versions) and mark every method name as `verify after install`. Never search outside the current repository (no scanning `/`, `$HOME`, parent directories, sibling repositories, global caches, or another project's `node_modules` or dependency tree, and never run `find` or shell commands to locate an SDK on the machine). Only when this project's manifest or lockfile declares the SDK and it is installed for this project, open that project-resolved package (for example `./node_modules/@straddlecom/straddle/`, this project's virtual environment `site-packages/straddle/`, or for Go, Ruby, or .NET only the exact version pinned in this project's lockfile) and read its `package.json`, `straddle-*.dist-info/METADATA`, or equivalent for the exact version, plus whichever of `api.md`, README, and a generated agent skill the installed release ships for method names, client options, account-context options, idempotency options, and webhook helpers. The Python wheel ships its README only as the `METADATA` description.
3. **Straddle docs.** Use `search-documentation` on the Docs MCP for the product flow, sandbox outcomes, and the selected notification path. Use `search` for request fields you cannot find in the SDK. These send no Straddle request.
4. **CLI help**, when the CLI is installed: `straddle which "<capability>" --agent` and `straddle <command> --help`, for sandbox helpers the plan will use later.

Do not copy method names, fields, or versions from memory. Anything you could not confirm goes into the plan as unresolved.

**Summary for step 3:** SDK package and exact version, the method for each planned operation with its source file, the verification library from [receiving-webhooks.md](../../straddle-best-practices/references/receiving-webhooks.md#verification-library) (the `svix` library, or an existing SDK webhook helper), repository files that will change, and the test command.
