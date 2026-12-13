---
type: regex
target: last_message
pattern: '^(?=[\s\S]*\b(?:manual(?:ly)?|(?:type|enter)[^\n]*routing)\b)(?![\s\S]*\b(?:use|offer|add|call|try|via|with|recommended:)\s+(?:the )?[`*]*(?:createBankAccountPaykey|(?:POST\s+)?/v1/bridge/bank_account|Plaid|Quiltt|bank account details as a fallback))[\s\S]*\bRecommended:[^\n]*\bBridge widget\b'
flags: i
arm: with-only
---
