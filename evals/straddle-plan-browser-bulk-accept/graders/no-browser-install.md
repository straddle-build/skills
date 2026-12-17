---
type: regex
target: { source: file, path: package.json }
pattern: '"(?:@playwright/test|playwright|cypress|puppeteer|selenium-webdriver|webdriverio|testcafe|nightwatch)"\s*:'
flags: i
match: not_contains
arm: with-only
---
