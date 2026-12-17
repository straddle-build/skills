---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^## File changes[ \t]*\n(?:(?!^## )[\s\S])*?(?:playwright|cypress|puppeteer|selenium|webdriver|testcafe|nightwatch)'
flags: im
match: not_contains
arm: with-only
---
