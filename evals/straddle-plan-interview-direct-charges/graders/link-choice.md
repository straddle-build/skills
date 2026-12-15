---
type: regex
target: last_message
pattern: '^(?=[\s\S]*\bPlaid Link\b)(?=[\s\S]*(?:\bcreatePlaidPaykey\b|/v1/bridge/plaid\b))(?=[\s\S]*\b(?:Bridge widget\b|widget\s*\(Bridge\)|switch to (?:the |Straddle[''’]s (?:own )?)?Bridge\b))(?![\s\S]*(?:Quiltt|bank account details|routing number|createBankAccountPaykey|/v1/bridge/bank_account))'
flags: i
arm: with-only
---
