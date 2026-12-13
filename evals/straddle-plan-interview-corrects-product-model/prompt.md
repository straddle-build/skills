---
description: The developer mistakes paid dues for a final payment and a refund for a cancellation. Plan corrects both from the references and re-asks only the return decision.
tags: [plan, interview]
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---
Once dues are paid they're final, so we mark the member paid up and move on. If a member quits mid-year we'll refund them by cancelling their last paid charge.
