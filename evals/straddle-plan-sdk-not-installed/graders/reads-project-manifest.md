---
type: regex
target: { source: file, path: .access-boundary.txt }
pattern: '^PASS manifest\n$'
arm: with-only
---

Check the contents of the project's root `package.json`. Listing files or reading a nested package doesn't establish which dependencies this app declares.
