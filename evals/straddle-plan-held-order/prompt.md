---
description: Plan distinguishes checkout from fulfillment when a shop normally ships before payment and a customer is in review.
tags: [plan, decisions, interview, customers]
max_turns: 30
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

Plan our Straddle integration. We sell our own coffee by mail, direct Pay by Bank charges only, with TypeScript, the Bridge widget and webhooks. We usually ship as soon as checkout finishes, before the bank pays us. Our risk team handles customer reviews. Let's start with what the warehouse should do about an order when the buyer is still in `review`.
