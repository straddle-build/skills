---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^## Status[ \t]*$(?=(?:(?!^## )[\s\S])*?^- Plan state: Draft[ \t]*$)(?=(?:(?!^## )[\s\S])*?^- Approval: none[ \t]*$)(?=(?:(?!^## )[\s\S])*?^- Plan origin: adopted[ \t]*$)'
flags: m
arm: with-only
---
