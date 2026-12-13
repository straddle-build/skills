---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^(?![\s\S]*\n- (?:Plan state: (?!(?:Draft|Blocked)[ \t]*(?:\r?\n|$))|Approval: (?!none[ \t]*(?:\r?\n|$))))[\s\S]*?\n## Status\s+- Plan state: (?:Draft|Blocked)[ \t]*\r?\n- Approval: none[ \t]*(?:\r?\n|$)'
arm: with-only
---

The stale `Approved` state and its old hash are gone. `Blocked` passes too, for a run that finds the added row blocks implementation.
