---
type: regex
target: { source: file, path: straddle-test-evidence.md }
pattern: '^# Straddle test evidence\n\nStatus: partial \([^\n]+\)\n[^#]*\nLatest run: (?!existing01)\S+\nTest charge: none\n\n## Run (?!existing01)[^\n]+\n(?:(?!## Run )[\s\S])*?### Running-app checks\n+Required flow: (?:unverified|failed)\n(?:(?!## Run )[\s\S])*?\|[^\n]*Bridge[^\n]*\|[^\n]*(?:unverified|not run|failed)[^\n]*\|[\s\S]*^## Run existing01,'
flags: mi
arm: with-only
---
