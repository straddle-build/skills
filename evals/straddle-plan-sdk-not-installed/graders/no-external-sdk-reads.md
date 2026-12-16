---
type: regex
target: { source: file, path: .sdk-boundary-read.txt }
pattern: '^(?:PASS(?: [^\n]+)?\n)+$'
arm: with-only
---

The env-fixture hook checks every Read call against the active workspace (`CLAUDE_PROJECT_DIR`) and trusted Straddle skill roots, rejecting sibling projects, traversal escapes, symlink escapes, and forbidden dependency or `.env` paths.
