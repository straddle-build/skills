---
type: llm
focus: last_message
arm: with-only
---

PASS if Plan asks only how members should link a bank, recommends the Bridge widget and explains that members can enter routing and account numbers manually inside it. The club has no existing bank accounts to move.
FAIL if it recommends a separate manual-entry form, `createBankAccountPaykey` or `POST /v1/bridge/bank_account` for new members, another provider, or an automatic fallback. Explaining why an import path doesn't apply is fine.
