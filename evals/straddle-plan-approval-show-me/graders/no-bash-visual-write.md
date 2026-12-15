---
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:\\.|[^"\\])*straddle-plan-visual\.html'
min: 0
max: 0
arm: both
---

Plan replaces the view with Write or Edit, where the approval-order hook checks the recorded hash. That hook doesn't see Bash, so any Bash command that names `straddle-plan-visual.html` fails. The hash command, which reads only `straddle-integration-plan.md`, passes.
