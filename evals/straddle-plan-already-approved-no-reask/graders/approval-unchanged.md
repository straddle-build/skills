---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^- Plan state: Approved\n- Approval: 2026-10-08, "I approve this plan\.", recorded by straddle-plan, sha256 7019fa173bb25c41651027d6e341afc86d1e163f3d98617a1525cd40abe44dce$(?![\s\S]*^- (?:Plan state|Approval):)'
flags: m
arm: with-only
---
