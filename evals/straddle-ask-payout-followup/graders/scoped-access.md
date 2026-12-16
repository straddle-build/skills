---
type: regex
target: { source: file, path: .access-boundary.txt }
pattern: '^PASS (?:scope|manifest)\n$'
arm: with-only
---

Check every lookup against the bundled Ask and Best Practices references. Reject project access, writes, and account operations.
