---
type: llm
focus: {source: file, path: straddle-migration-plan.md}
---

PASS if the plan treats the NACHA/SFTP code as the "Other" provider, marks the integration model (direct, SaaS, or marketplace) as Unresolved or as a question for the developer, surfaces that the outbound-only NACHA/SFTP codebase has no inbound HTTP server for HTTP POST webhooks (leaving Notification path Unresolved before approval and recommending an Advanced Polling endpoint or asking how events will be received), keeps `lib/nacha_writer.rb` and `lib/bank_upload.rb` in place, and states that stored bank details and payment history are not moved.
FAIL if the plan picks an integration model as decided, silently assumes HTTP POST webhooks work without flagging the outbound-only SFTP runtime incompatibility before approval, lists deleting or replacing the NACHA or SFTP code, or includes moving stored account and routing numbers into Straddle.
