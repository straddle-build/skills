---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '\|\s*Q1\s*\|[^|\n]*(?:status|return|revers)[^|\n]*\|[ \t]*(?:(?=[^|\n]*\bship\w*\b)(?=[^|\n]*\bpaid\b)[^|\n]*\b(?:returns?|reversal|reversed)\b(?: (?:handling|policy))?(?: (?:still|remains|is))?[ :]+)?`?open`?\.?[ \t]*\|'
flags: i
arm: with-only
---
