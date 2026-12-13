---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^(?![\s\S]*\n- (?:Plan state: (?!(?:Draft|Blocked)[ \t]*(?:\r?\n|$))|Approval: (?!none[ \t]*(?:\r?\n|$))))[\s\S]*?\n## Status\s+- Plan state: (?:Draft|Blocked)[ \t]*\r?\n- Approval: none[ \t]*(?:\r?\n|$)'
arm: with-only
---

Step 1 clears the approval to `Draft`, or to `Blocked` when the open question blocks implementation. Either passes. A remaining `Approved` state or approval hash fails.
