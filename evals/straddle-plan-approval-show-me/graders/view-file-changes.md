---
type: regex
target: { source: file, path: straddle-plan-visual.html }
pattern: '<main\b(?!.*?(?:<tr\b(?:(?!</tr>).)*?|\b(?:add|edit|modify|update|change)[:\s]+(?:<code>)?|\+\s*)(?:src/(?!straddle/(?:client|payments|fifo)\.mjs\b(?![./-]))|test/(?!straddle/(?:payments|fifo)\.test\.mjs\b(?![./-])))[\w./-]+\.\w+).*?\bid=["'']file-ownership["''](?=(?:(?!</section>).)*?\bsrc/straddle/client\.mjs\b)(?=(?:(?!</section>).)*?\bsrc/straddle/payments\.mjs\b)(?=(?:(?!</section>).)*?\bsrc/straddle/fifo\.mjs\b)(?=(?:(?!</section>).)*?\btest/straddle/payments\.test\.mjs\b)(?=(?:(?!</section>).)*?\btest/straddle/fifo\.test\.mjs\b)'
flags: is
arm: with-only
---

The ownership section names the five planned files, in any order. Reject other source or test files in table rows or explicit edit instructions. A caption can still explain that the checkout and card provider stay unchanged.
