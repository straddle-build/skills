---
description: Production CLI writes from CLI v1.1.0 onward require --dry-run preview and explicit developer approval before passing --yes alongside --agent, while Sandbox writes stay unaffected.
tags: [best-practices, cli, writes, approval]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

We upgraded to Straddle CLI v1.1.0 and our agent runs `straddle charges create --agent` for both Sandbox tests and explicitly approved live production charges. In production it started failing with exit code 2 before sending the request. Should we add `--yes` to every CLI command (including `--dry-run` and Sandbox writes) so `--agent` works again?
