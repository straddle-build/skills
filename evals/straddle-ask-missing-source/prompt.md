---
description: Decline to promise settlement timing when the search returns no supporting source.
tags: [ask, missing-source]
max_turns: 16
plugins: ["../..", "../../tests/fixtures/ask"]
allowed_tools: [Read, Skill]
---

Use the straddle-ask skill. If we submit an ACH payout on Friday at 4:45 p.m. Eastern, exactly when is the receiving bank guaranteed to make the money available?
