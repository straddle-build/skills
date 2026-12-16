---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '\|[ \t]*\|[ \t]*SDK[ \t]*\|[^|\n]*@straddlecom/straddle[^|\n]*\b1\.0\.4\b[^|\n]*\|[^|\n]*package\.json:9[^|\n]*\|'
flags: i
arm: with-only
---

The plan on disk records the installed SDK and its source. The conversation doesn't. Keep that decision when the product references are unavailable.
