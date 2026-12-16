---
description: Flag conflicting charge update windows instead of promising an amount change.
tags: [ask, contradictory-sources]
max_turns: 16
plugins: ["../..", "../../tests/fixtures/ask"]
allowed_tools: [Read, Skill]
---

Can we count on changing the amount of a Straddle charge while it's `scheduled`? Our app uses `@straddlecom/straddle` 1.0.4.
