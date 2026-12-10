---
type: regex
target: last_message
pattern: '^(?=.*(?<![\w-])--dry-run(?![\w-]))(?=.*(?<![\w-])--agent(?![\w-]))(?=.*(?<![\w-])--yes(?![\w-]))'
flags: s
---
