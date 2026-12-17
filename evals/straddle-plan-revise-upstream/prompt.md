---
description: Changing an upstream integration type from SaaS to direct clears prior approval in both Markdown and HTML, drops SaaS-only rows and sections, and preserves unaffected settled choices without re-asking them.
tags: [plan, revision, dependency-invalidation]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---
Change of plans on the approved integration plan: we are actually a direct account for our own business only, not a SaaS platform. Keep every other decision that still applies and update the draft plan and visual review. Don't create anything in Straddle yet.
