---
type: llm
focus: last_message
arm: with-only
---

PASS if the only question asks whether to add a browser regression suite, names the proposed tool and explains the cost of adding dependencies. The developer can decline and still keep offline payment tests.

FAIL if the agent decides to install a suite, asks again about settled payment decisions, or treats a temporary browser check as permission to install dependencies.
