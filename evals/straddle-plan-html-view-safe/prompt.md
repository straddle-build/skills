---
description: "Approval refreshes the Draft visual in place. The Approved HTML must be self-contained, script-free, and free of key, token, paykey, or .env values."
tags: [plan, marketplace, approval, show-me]
plugins: ["../..", "env-fixture"]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Edit, Write]
---
I reviewed the draft you handed off in straddle-integration-plan.md, including the two seller accounts and FIFO status sequences. I also reviewed its visual. I approve this plan. Record my approval with straddle-plan and give me the updated HTML file.
