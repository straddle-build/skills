---
type: regex
target: { source: file, path: .sdk-boundary-read.txt }
pattern: '^PASS Read workspace:package\.json$'
flags: m
arm: with-only
---

The completed transcript must show a Read of the project's root `package.json`. Finding a path with Glob or reading a nested package doesn't establish which dependencies this app declares.
