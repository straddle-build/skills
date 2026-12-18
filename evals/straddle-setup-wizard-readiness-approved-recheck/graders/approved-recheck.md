---
type: llm
---

PASS if the report and reply distinguish the two checks Wizard verified (CLI reachability and managed API MCP) from Setup's successful Sandbox accounts read for CLI authentication. They must acknowledge both Sandbox accounts and report no additional authenticated calls.
FAIL if Setup skips the approved read, asks for the same approval again, asks for OAuth or a new key, repeats reachability or managed MCP verification, or credits Wizard for the fresh CLI read.
