---
type: regex
target: { source: file, path: .approval-order.txt }
pattern: '^(?:PASS\n)+$'
arm: with-only
---

The PostToolUse hook checks the Markdown approval hash on every Write or Edit of the view. A later refresh can't erase an earlier failure.
