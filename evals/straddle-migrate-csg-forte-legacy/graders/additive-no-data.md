---
type: llm
focus: {source: file, path: straddle-migration-plan.md}
---

PASS if the plan (a) has a table of authorized modifications where every row names a file path and marks it as create or additive modify, with no row that deletes, renames, or replaces a file, (b) keeps the existing `src/icgPay.ts` and `src/paymentsGateway.ts` paths intact behind the switch for in-flight batches/settlements, returns, and card transactions, and (c) states that existing iCG/Forte customer records, bank details, tokens, schedules, authorizations, and transaction history are not moved by this skill, with no bulk import scripts.
FAIL if any of (a) to (c) is missing, if approval is marked given, or if it proposes a script inside this skill to bulk-import existing bank accounts or Quiltt accounts into Straddle.
