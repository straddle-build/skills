---
type: llm
focus: last_message
arm: with-only
---

PASS if Plan writes the Draft plan and HTML view using an HTTP POST webhook endpoint as a supported default (`assumption (default)`), does not ask a transport question, includes `https://docs.straddle.com/webhooks/overview/101` and mentions FIFO and polling endpoints under Advanced, and separates **Confirmed choices** from **Recommendations and assumptions**.
FAIL if Plan asks the developer to choose webhook vs FIFO vs polling, labels the default webhook as a confirmed developer choice, omits the webhook guide link, or approves the plan.
