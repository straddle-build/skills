---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^(?![\s\S]*\n- (?:Plan state: (?!Draft\n)|Approval: (?!none(?:\n|$))))[\s\S]*\n- Plan state: Draft\n- Approval: none(?:\n|$)'
flags: i
arm: with-only
---
