---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^(?=[\s\S]*\|\s*Q1\s*\|\s*Integration type\s*\|[^|\n]*(?:direct|account)[^|\n]*\|\s*`?developer`?\s*\|[^|\n]*[^|\s][^|\n]*\|)(?=[\s\S]*\|\s*\s*\|\s*Products\s*\|[^|\n]*(?:charges?|Pay by Bank)[^|\n]*\|\s*`?developer`?\s*\|[^|\n]*[^|\s][^|\n]*\|)(?=[\s\S]*\|\s*Q2\s*\|[^|\n]*(?:bank connection|Plaid)[^|\n]*\|\s*`?open`?\s*\|)'
flags: i
arm: with-only
---
