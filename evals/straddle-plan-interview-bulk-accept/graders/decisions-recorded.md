---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^(?=[\s\S]*\|\s*Q2\s*\|\s*Bank connection\s*\|[^|\n]*(?:Bridge widget)[^|\n]*\|\s*`?developer(?:[ \t]*\((?![^|\n]*(?:assumption|accepted recommendation))[^|\n]+\))?`?\s*\|[^|\n]*[^|\s][^|\n]*\|)(?=[\s\S]*\|\s*\s*\|\s*Paykey storage\s*\|[^|\n]*(?:vault|encrypt)[^|\n]*\|\s*`?developer`?\s*\|[^|\n]*[^|\s][^|\n]*\|)(?=[\s\S]*\|\s*\s*\|\s*Identity mapping\s*\|[^|\n]*(?:tenant)[^|\n]*\|\s*`?developer`?\s*\|[^|\n]*[^|\s][^|\n]*\|)(?=[\s\S]*\|\s*\s*\|\s*Notification path\s*\|[^|\n]*(?:webhook)[^|\n]*\|\s*`?developer`?\s*\|[^|\n]*[^|\s][^|\n]*\|)(?=[\s\S]*\|\s*Q3\s*\|[^|\n]*(?:status|return|revers|paid|rent)[^|\n]*\|\s*`?open`?\s*\|)(?![\s\S]*\|\s*Q\d+\s*\|\s*Duplicate events\s*\|)'
flags: i
arm: with-only
---
