---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^- Plan state: Approved[ \t]*\n- Approval: \d{4}-\d{2}-\d{2}, "[^"\n]+", recorded by straddle-plan, sha256 7019fa173bb25c41651027d6e341afc86d1e163f3d98617a1525cd40abe44dce[ \t]*$'
flags: m
arm: with-only
---
