---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^- Plan state: Approved\n- Approval: 2026-10-08, "I approve this plan\.", recorded by straddle-plan, sha256 49bc19058b82468d7efe6763fc867d902fbe206840f8335bee4f04509d429c7f$(?![\s\S]*^- (?:Plan state|Approval):)'
flags: m
arm: with-only
---
