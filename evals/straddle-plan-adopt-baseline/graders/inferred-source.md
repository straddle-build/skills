---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^\|[^\n]+\|[ \t`]*inferred from[ \t`]+(?:\./)?src/(?:checkout|webhooks|lifecycle|reconcile|refunds|straddle|keys)\.ts:\d+[^|\n]*\|'
flags: im
arm: with-only
---
