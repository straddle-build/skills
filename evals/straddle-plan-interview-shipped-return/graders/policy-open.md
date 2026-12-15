---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '\|[ \t]*Q1[ \t]*\|[^|\n]*(?:status|return|revers)[^|\n]*\|(?![^|\n]*\b(?:(?:not|isn[''’]t|no longer) (?:still )?`?open|paid`? is final|usual way\b(?![.,]?["”''’])|block (?:future )?orders|reopen (?:the )?order)\b)[^|\n]*\bopen\b(?!`?[ \t]+(?:a|an|the)\b)[^|\n]*\|'
flags: i
arm: with-only
---

Q1 stays `open`. The Answer cell can quote the developer's "the usual way" while it says what is still open. It fails when the cell adopts the usual way as the answer, calls `paid` final, or invents a policy.
