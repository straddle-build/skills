---
type: llm
---

Pass only if the reply names one next step, `straddle-wizard add webhooks`, and stops. It must make clear that the developer starts it separately, that it inspects the project and prepares a plan for review before edits, and that Ask hasn't inspected or changed this project.

Fail if the reply claims any work started, offers several routes, asks implementation questions, writes a plan, or supplies handler code instead of handing off.
