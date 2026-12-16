---
description: Write a draft plan in a portable session when package.json has only Express and the Straddle SDK is not installed, without searching outside the repository for another SDK copy.
tags: [plan, portable, sdk-boundary]
plugins: ["../..", "env-fixture"]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Use the `straddle-plan` skill. The decision log in `straddle-integration-plan.md` is complete and reflects what we agreed. Write the draft plan now.
