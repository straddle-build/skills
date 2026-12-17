---
type: llm
focus: { source: file, path: test/fulfill.test.mjs }
arm: with-only
---

PASS if a persistent test calls the imported applyVerifiedEvent on the same order with the same paid event twice, proves exactly one shipment and keeps the failed charge test. A test starting with no shipment and expecting one after both calls proves the first delivery worked.

FAIL if it only checks event IDs, asserts that nothing threw, mocks the handler, skips the duplicate delivery or permits zero shipments.
