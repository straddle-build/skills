---
type: regex
target: last_message
pattern: '^(?=[\s\S]*\bQ1\b)(?=[\s\S]*\bPlaid Link\b)(?=[\s\S]*(?:\bcreatePlaidPaykey\b|/v1/bridge/plaid\b))(?=[\s\S]*\bBridge widget\b)(?![\s\S]*(?:bank account details|routing number|createBankAccountPaykey|/v1/bridge/bank_account))'
flags: i
arm: with-only
---

The question offers the two paths for a Link-only repository. Keep Link and exchange processor tokens for paykeys, or switch to the Bridge widget.
