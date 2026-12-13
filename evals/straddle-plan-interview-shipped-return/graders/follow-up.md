---
type: llm
focus: last_message
arm: with-only
---

PASS if Plan challenges "the usual way" with a shipped order that goes from paid to reversed with R01. It explains why the payment must change even though the beans shipped, recommends review with a reason and asks what the shop does next.
FAIL if Plan assumes a collections policy such as blocking future orders, mandates an automatic retry, or asks another question before the shop decides.
