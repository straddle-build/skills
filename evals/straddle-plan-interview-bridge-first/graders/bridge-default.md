---
type: regex
target: last_message
pattern: '^(?=[\s\S]*\b(?:manual(?:ly)?|(?:type|enter)[^\n]*routing)\b)(?![\s\S]*(?:^|[.!?\n])(?:(?!\b(?:no|not|never|without)\b|n[''’]t\b)[^.!?\n])*\b(?:use|offer|add|call|try|via|with|recommended\*{0,2}:\*{0,2})\s+(?:the )?[`*]*(?:createBankAccountPaykey|(?:POST\s+)?/v1/bridge/bank_account|Plaid|Quiltt|bank account details as a fallback))[\s\S]*\bRecommended\*{0,2}:\*{0,2}[^\n]*\bBridge widget\b'
flags: i
arm: with-only
---
