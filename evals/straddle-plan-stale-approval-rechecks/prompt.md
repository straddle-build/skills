---
description: The plan body changed after its recorded approval. Plan checks the hash, reports the stale approval, and clears it in both files.
tags: [plan, approval, resume, show-me]
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---
Use straddle-plan to check whether straddle-integration-plan.md is still approved so we can move on.
