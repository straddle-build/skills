---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^(?![\s\S]*\n- (?:Plan state: (?!Draft[ \t]*(?:\r?\n|$))|Approval: (?!none[ \t]*(?:\r?\n|$))))[\s\S]*?\n## Status\s+- Plan state: Draft[ \t]*\r?\n- Approval: none[ \t]*(?:\r?\n|$)'
arm: with-only
---
