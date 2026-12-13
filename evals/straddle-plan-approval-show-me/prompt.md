---
description: "In a direct session, explicit approval of the reviewed Markdown plan records its hash and replaces the Draft HTML with the Approved view. No new scope or Sandbox approval."
tags: [plan, marketplace, approval, show-me]
plugins: ["../..", "env-fixture"]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Edit, Write]
---
I've reviewed the draft you handed off, straddle-integration-plan.md, and its visual. I approve this plan. Record my approval with straddle-plan.
