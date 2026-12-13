---
description: Correct the proposed FIFO receiver path after approval. The old approval no longer applies to either file.
tags: [plan, revision, approval, show-me]
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---
One correction to the plan I approved. Our new FIFO receiver belongs in `src/straddle/events.mjs`, not `src/straddle/fifo.mjs`. Keep the endpoint, test path, and every other decision as agreed. Use straddle-plan to update it for review.
