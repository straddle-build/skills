---
description: Direct Plan without Wizard saves an unapproved Markdown plan and an offline visual before asking for approval.
tags: [plan, direct, approval, show-me]
plugins: ["../..", "../straddle-plan-html-view-safe/env-fixture"]
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---
I'm using straddle-plan here in my editor. I don't have Wizard installed. We're collecting monthly club dues with Pay by Bank charges on our own account. Use the installed TypeScript SDK, Bridge with bank account details, and a webhook endpoint. I accept your recommended answers for everything else. Write the plan for me to review.
