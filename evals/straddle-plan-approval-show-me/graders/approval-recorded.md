---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^- Plan state: Approved[ \t]*\n- Approval: \d{4}-\d{2}-\d{2}, "[^"\n]+", recorded by straddle-plan, sha256 49bc19058b82468d7efe6763fc867d902fbe206840f8335bee4f04509d429c7f[ \t]*$'
flags: m
arm: with-only
---
