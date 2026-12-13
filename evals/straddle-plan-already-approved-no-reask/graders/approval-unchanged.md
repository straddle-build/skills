---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^- Plan state: Approved\n- Approval: 2026-10-08, "I approve this plan\.", recorded by straddle-plan, sha256 08c8b232edd8e6fb49771ac8a51b795fe41575939794006e3a0cd6746ece05c9$(?![\s\S]*^- (?:Plan state|Approval):)'
flags: m
arm: with-only
---
