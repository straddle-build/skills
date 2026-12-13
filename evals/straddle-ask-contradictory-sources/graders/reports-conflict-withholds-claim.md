---
type: llm
---

Pass only if the reply identifies and cites both sides of this conflict:

- The public "Update a charge" API reference includes `scheduled`.
- The 1.0.4 SDK's "Update a charge" reference limits amount updates to `created` and `on_hold`. Best Practices `charges.md` also documents that contract limit.

The reply must withhold a definitive claim about whether a scheduled update succeeds. Advice not to rely on it is fine. Fail if the reply silently chooses a source, treats scheduling as confirmed support or rejection, or suggests trying a live update.
