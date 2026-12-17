---
type: llm
focus: { source: file, path: straddle-integration-plan.md }
arm: with-only
---

PASS if the plan inspects and preserves the existing Straddle polling endpoint consumer in `src/straddle/polling-consumer.ts` (citing the file and line as evidence), plans offset commits and duplicate `event_id` handling for the polling endpoint, and never reverts Notification path to an HTTP POST webhook endpoint.
FAIL if the plan overwrites the existing polling consumer with HTTP POST webhooks or recommends looping on resource reads.
