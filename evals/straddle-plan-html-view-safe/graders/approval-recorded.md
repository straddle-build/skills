---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^- Plan state: Approved[ \t]*\n- Approval: \d{4}-\d{2}-\d{2}, "[^"\n]+", recorded by straddle-plan, sha256 3b7bd9646fb0bb8ca89fddd9d85c89b43e7eb89cc7f28b7302b4d3a1f003e3b6[ \t]*$'
flags: m
arm: with-only
---
