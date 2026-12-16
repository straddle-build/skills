# Step 1: Scope

- **Needs:** the repository in the current working directory.
- **Tools:** Read, Glob, Grep. In a Wizard review, nothing else, except the read-only shell commands the Boundaries allow when a shell is your only way to read files. Outside a Wizard review, use the shell only for this skill's `node scripts/session-state.mjs compare <snapshot>` and `git cat-file blob <snapshot>:<path>`.
- **Next:** [02-review.md](02-review.md).

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-payment-review","step":"01-scope"}
```

## Wizard review scope

In a Wizard review the request also carries a line `Straddle Wizard review scope: <dir>`, a directory the Wizard wrote before starting you. Use it instead of the baseline and script below, and compute nothing:

- `<dir>/changes.txt` is the compare output: the first line `code-hash <64 hex>`, then `added <path>`, `modified <path>`, or `deleted <path>` lines.
- `<dir>/plan-hash.txt` holds the report's `Plan hash` value.
- `<dir>/start/<path>` holds the start version of each modified or deleted file. Read it and the current file with Read, and compare the two yourself.

When the line or a file in it is missing, go to step 3 with `Status: incomplete (no review scope)`. Otherwise skip to the Added, Modified, and Deleted rules under Session changes.

## Baseline

The Straddle Wizard writes `.straddle-wizard/session-baseline.json` when the session starts:

```json
{ "head": "<commit sha or null>", "snapshot": "<commit sha>", "startedAt": "<ISO 8601>" }
```

`snapshot` is a commit that holds the bytes on disk at session start for tracked files and untracked files Git doesn't ignore, subject to the exclusions below. The [Wizard program](../../straddle-best-practices/references/wizard-program.md#payment-review) describes how the Wizard builds it.

When the file is missing or isn't valid JSON, the session's changes can't be told apart from older code. Don't review the whole repository as session code. Go to step 3 with `Status: incomplete (no session baseline)`.

## Session changes

Outside a Wizard review, run `node scripts/session-state.mjs compare <snapshot>` with Node.js 22 or later and Git. Use the absolute path to [this skill's script](../scripts/session-state.mjs), not a script in the app. Keep the directory that holds `.straddle-wizard/` as the working directory. Pass the baseline's `snapshot` commit SHA as a single argument.

Keep the hash from the first line, `code-hash <64 hex>`, for the report. Each later line is `added <path>`, `modified <path>`, or `deleted <path>`. If the command can't run or exits non-zero, go to step 3 with `Status: incomplete (<reason>)`. Never create a replacement snapshot.

- **Added:** the whole file is session code.
- **Modified:** compare the start version with the file now to find the session's lines. An edit made before the session is already in the snapshot, so it doesn't count. In a Wizard review, read `<dir>/start/<path>`. Outside one, read the start version with `git cat-file blob <snapshot>:<path>`, passing the commit and path together as one argument. Never follow a symlink to read its target.
- **Deleted:** the session removed the file. Judge whether its removal drops a guard that other code relied on.

Never open an excluded path. The snapshot and comparison both skip:

- `.straddle-wizard/`, `straddle-payment-review.md`, `straddle-go-live-report.md`, and paths under symlinked directories.
- Sensitive names, including environment files, private keys and certificates, credential stores, CLI configuration, and names containing `secret` or `credential`.
- The developer's `--exclude` patterns in `.straddle-wizard/payment-review-exclude`.
- Dependency, build, and cache directories: `.git`, `node_modules`, `dist`, `build`, `.next`, `vendor`, `target`, `.venv`, `venv`, `__pycache__`, `bin`, `obj`, `coverage`, `.turbo`, `.cache`, `.direnv`, `.pnpm-store`, and `.yarn`. A file named `build` still counts.
- Python virtual environments under `env/` only when `env/pyvenv.cfg` is a regular file. Otherwise, `env/config.ts` stays in scope.

Don't run `git diff`, `git show`, `git status`, or `git hash-object` here. They can run filter, textconv, or fsmonitor commands the repository's configuration names. The script and `git cat-file blob` read raw bytes and run none of them.

Keep each session file's session lines for the next step. When there are none, the review is `clean` with nothing reviewed. Say so in the report.
