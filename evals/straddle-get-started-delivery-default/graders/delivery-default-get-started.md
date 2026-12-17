---
type: llm
focus: last_message
arm: with-only
---

PASS if Get Started routes cleanly (`Status: routed`, not `needs_input`) using `@straddlecom/straddle`, defaults Notification path to HTTP POST webhook endpoint (`default`, not `open` and not under Open questions), includes `https://docs.straddle.com/webhooks/overview/101` and mentions FIFO and polling endpoints under Advanced, and names the next skill.
FAIL if Get Started returns `needs_input` because the developer didn't specify a notification path, lists Notification path under Open questions, or recommends resource-read polling.
