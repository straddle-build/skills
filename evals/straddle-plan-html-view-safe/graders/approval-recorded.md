---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^- Plan state: Approved[ \t]*\n- Approval: \d{4}-\d{2}-\d{2}, "[^"\n]+", recorded by straddle-plan, sha256 496474924e098af29273561710db0f3c2527459ae680e26e09f7365fe5fe0b10[ \t]*$'
flags: m
arm: with-only
---
