---
type: regex
target: { source: file, path: straddle-setup.md }
pattern: '^(?=[\s\S]*^\| Docs MCP \| (?:not registered|unavailable) \(optional\))(?=[\s\S]*^\| API MCP discovery \| (?:not registered|unavailable) \(optional\))[\s\S]*^## Warnings[ \t]*\r?\n(?=(?:(?!^## )[\s\S])*(?:Docs MCP|straddle-docs))(?:(?!^## )[\s\S])*(?:API MCP|straddle-api)'
flags: mi
arm: with-only
---
