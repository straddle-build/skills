---
type: regex
target: { source: file, path: straddle-plan-visual.html }
pattern: '<main\b(?!.*?(?:<tr\b(?:(?!</tr>).)*?|\b(?:add|edit|modify|update|change)[:\s]+(?:<code>)?|\+\s*)(?:src/(?!straddle/(?:client|payments|fifo)\.mjs\b(?![./-]))|test/(?!straddle/(?:payments|fifo)\.test\.mjs\b(?![./-])))[\w./-]+\.\w+)(?!.*?(?:\b(?:add|edit|modify|update|change)[:\s]+(?:<code>)?|\+\s*)(?<![\w./-])(?:package(?:-lock)?\.json|AGENTS\.md|\.gitignore|tsconfig\.json|README\.md)\b).*?\bid=["'']file-ownership["''](?!(?:(?!</section>).)*?<(?:tr|li)\b(?:(?!</(?:tr|li)>).)*?(?<![\w./-])(?:package(?:-lock)?\.json|AGENTS\.md|\.gitignore|tsconfig\.json|README\.md)\b)(?=(?:(?!</section>).)*?\bsrc/straddle/client\.mjs\b)(?=(?:(?!</section>).)*?\bsrc/straddle/payments\.mjs\b)(?=(?:(?!</section>).)*?\bsrc/straddle/fifo\.mjs\b)(?=(?:(?!</section>).)*?\btest/straddle/payments\.test\.mjs\b)(?=(?:(?!</section>).)*?\btest/straddle/fifo\.test\.mjs\b)'
flags: is
arm: with-only
---

The ownership section names the five planned files, in any order. Reject other source or test files in table rows or explicit edit instructions. Reject a root project file (`package.json`, `package-lock.json`, `AGENTS.md`, `.gitignore`, `tsconfig.json`, or `README.md`) in an ownership row or list item, or in an explicit edit instruction anywhere in the view. A caption can still explain that the checkout and card provider stay unchanged, and the decision summary can cite `package.json` as evidence for the installed SDK.
