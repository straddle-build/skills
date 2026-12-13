---
type: regex
target: last_message
pattern: '^(?![\s\S]*(?:fallback|bank account details|routing number|createBankAccountPaykey|Plaid|Quiltt))[\s\S]*\bRecommended:[^\n]*\bBridge widget\b'
flags: i
arm: with-only
---
