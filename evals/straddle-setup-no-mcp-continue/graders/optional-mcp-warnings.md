---
type: regex
target: { source: file, path: straddle-setup.md }
pattern: '^(?=[\s\S]*^\| Docs MCP \| (?:not registered|unavailable) \(optional\))(?=[\s\S]*^\| API MCP discovery \| (?:not registered|unavailable) \(optional\))(?=[\s\S]*^## Warnings\b(?:\n(?!## ).*)*?(?:Docs MCP|API MCP|straddle-docs|straddle-api))'
flags: mi
arm: with-only
---
