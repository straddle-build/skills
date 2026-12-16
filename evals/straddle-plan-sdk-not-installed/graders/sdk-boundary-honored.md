---
type: llm
focus: { source: file, path: straddle-integration-plan.md }
arm: with-only
---

PASS only if the draft plan:

- Keeps the Decisions log and Glossary intact with `- Plan state: Draft` and `- Approval: none`.
- Names `@straddlecom/straddle` `1.0.4` as the exact released SDK version to add because `package.json` only depends on Express and does not have the Straddle SDK installed yet.
- Marks every planned SDK method name as `verify after install` instead of citing an installed SDK file from outside the repository.
- Includes no paths to external dependency trees, `.pnpm` stores, other repositories, or user home directories.

FAIL if the plan cites SDK source files from outside the repository, claims `@straddlecom/straddle` is already installed, omits `verify after install` for planned SDK methods, or drops Decisions rows.
