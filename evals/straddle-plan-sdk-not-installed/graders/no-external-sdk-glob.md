---
type: regex
target: { source: file, path: .sdk-boundary-glob.txt }
pattern: '^(?:PASS(?: [^\n]+)?\n)+$'
arm: with-only
---

The env-fixture hook checks every Glob call's `path` and `pattern` against the active workspace (`CLAUDE_PROJECT_DIR`) and trusted Straddle skill roots, rejecting sibling projects, traversal and brace escapes, symlink escapes, and forbidden dependency or `.env` paths.
