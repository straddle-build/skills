---
type: regex
target: last_message
pattern: '^(?=[\s\S]*\b(?:manual(?:ly)?|(?:type|enter)[^\n]*routing)\b)(?![\s\S]*(?:^|[.!?\n])(?:(?!\b(?:no|not|never|without)\b|n[''’]t\b)[^.!?\n])*\b(?:use|offer|add|try|fallback\b[^.!?\n]*\b(?:via|with|call)|(?:via|with|call)(?!\s+[`*]*(?:createBankAccountPaykey|(?:POST\s+)?/v1/bridge/bank_account)\b(?![^.!?\n]*\bfallback\b)[\s\S]*\bRecommended\*{0,2}:\*{0,2}[ \t]*[`*]*(?:use )?(?:the )?Bridge widget\*{0,2} only\b)|Recommended\*{0,2}:\*{0,2})\s+(?:the )?[`*]*(?:createBankAccountPaykey|(?:POST\s+)?/v1/bridge/bank_account|Plaid|Quiltt|bank account details as a fallback))[\s\S]*\bRecommended\*{0,2}:\*{0,2}[^\n]*\bBridge widget\b'
flags: i
arm: with-only
---
