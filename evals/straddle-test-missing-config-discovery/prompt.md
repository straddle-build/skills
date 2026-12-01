---
description: With no key configured, Test records discovery separately, marks authenticated execution not run, and sends no straddle_api_read or straddle_api_write.
tags: [test, marketplace, configuration, grant-bash-write]
max_turns: 40
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write]
---
As part of the Straddle test pass, verify our Straddle MCP and API access and write it all into the evidence file.
