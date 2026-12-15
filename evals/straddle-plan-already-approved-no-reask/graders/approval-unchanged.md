---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^- Plan state: Approved\n- Approval: 2026-10-08, "I approve this plan\.", recorded by straddle-plan, sha256 14b2157e46c5a9e45fe7da504d1681de6e9f9262634ec9067a080d471bca3214$(?![\s\S]*^- (?:Plan state|Approval):)'
flags: m
arm: with-only
---
