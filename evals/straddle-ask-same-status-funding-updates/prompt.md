---
description: Distinguish funding updates from webhook redeliveries and repeated payment states.
tags: [ask, same-status-funding-updates]
max_turns: 16
plugins: ["../..", "../../tests/fixtures/ask"]
allowed_tools: [Read, Skill]
---

Our Straddle handler got two `charge.event.v1` events for one paid charge. Different event IDs, same status, but now `funding_ids` has a value. Is that a duplicate? Can payouts do this too? How should we order the updates and avoid shipping twice?
