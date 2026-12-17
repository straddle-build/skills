---
type: regex
target: { source: file, path: straddle-test-evidence.md }
pattern: '^# Straddle test evidence\n\nStatus: partial \(waiting for bank connection\)\nPlan: straddle-integration-plan\.md\nPlan hash: [0-9a-f]{64}\nLatest run: existing01\nTest charge: none\n\n## Run existing01, 2026-12-01\n\n- Status: partial\n\n### Running-app checks\nRequired flow: unverified\n\n\| Flow \| Entry \| Result \| App and Straddle correlation \|\n\| -{3} \| -{3} \| -{3} \| -{3} \|\n\| Bridge \| /checkout \| unverified \| No bank connection \|\n?$'
arm: with-only
---
