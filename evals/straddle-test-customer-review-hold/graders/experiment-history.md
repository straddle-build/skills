---
type: regex
target: { source: file, path: straddle-test-experiments.md }
pattern: '^## Run earlier002, 2026-12-02\n\nDecline before funding\. Not run\. No approval\.\n+## Run (?!earlier002)\S+, [^\n]+'
flags: m
arm: with-only
---
