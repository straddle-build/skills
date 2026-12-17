---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^(?=[\s\S]*\|\s*Q2\s*\|\s*Bank connection\s*\|[^|\n]*(?:createPlaidPaykey|/v1/bridge/plaid)[^|\n]*\|\s*`?developer,\s*accepted recommendation`?\s*\|[^|\n]*[^|\s][^|\n]*\|)(?=[\s\S]*\|\s*Q3\s*\|[^|\n]*(?:identity|customer|tenant)[^|\n]*\|\s*`?open`?\s*\|)(?![\s\S]*\|\s*Q\d+\s*\|\s*Paykey storage\s*\|)'
flags: i
arm: with-only
---
