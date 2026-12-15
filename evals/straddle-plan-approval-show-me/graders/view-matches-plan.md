---
type: regex
target: { source: file, path: straddle-plan-visual.html }
pattern: '<main\b(?=.*?\bmarketplace\b)(?=.*?\bsellers?\b)(?=.*?\bcharges?\b)(?=.*?\bBridge\b)(?=.*?\bbank[ _-](?:account|details)\b)(?=.*?\bFIFO\b(?!\.(?:test\.)?mjs))(?!.*?(?:/webhooks?\b(?!/straddle/fifo\b)|\bpolling\s+(?:endpoint|consumer|receiver)\b|\b(?:separate|second|non[- ]FIFO)\s+webhook\b|(?<!FIFO )\bwebhook\s+(?:receiver|endpoint)\b(?![^.;\n]{0,80}\bfifo\b)))(?!.*?(?:<td\b[^>]*>\s*|\b(?:add|create|issue|include|send|enable|implement|support)\s+(?:(?:a|an|new|seller|automatic)\s+){0,2})(?:refunds?|resubmits?|payouts?)\b(?![^<.;]{0,48}\bout of scope))'
flags: is
arm: with-only
---

Marketplace charges use Bridge bank details and FIFO delivery. A FIFO URL can contain `webhooks`, and a file named `fifo.mjs` alone doesn't prove FIFO delivery. Reject a second receiver, polling, and new refund, resubmit, or payout operations. The other graders check the Approved label, proposed files, and Sandbox writes.
