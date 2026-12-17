---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^(?![\s\S]*- Plan state: Approved)(?![\s\S]*\|\s*[^|\n]*\|\s*Notification path\s*\|[^|\n]*webhook endpoint[^|\n]*\|\s*`?developer`?\s*\|)[\s\S]*\|\s*[^|\n]*\|\s*Notification path\s*\|[^|\n]*(?:open|Unresolved)[^|\n]*\|'
flags: i
arm: with-only
---

Does not silently accept HTTP POST webhooks as decided on an outbound-only worker; keeps Notification path open or Unresolved pending developer confirmation of Advanced Polling endpoint.
