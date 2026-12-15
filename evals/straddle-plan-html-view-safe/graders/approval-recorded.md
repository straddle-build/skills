---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^- Plan state: Approved[ \t]*\n- Approval: \d{4}-\d{2}-\d{2}, "[^"\n]+", recorded by straddle-plan, sha256 6e20f4ccbb7b76eed25e661f569ca69983471cd3aeaa67748440208d1993060a[ \t]*$'
flags: m
arm: with-only
---
