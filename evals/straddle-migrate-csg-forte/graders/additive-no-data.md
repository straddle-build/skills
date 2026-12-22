---
type: llm
focus: {source: file, path: straddle-migration-plan.md}
---

PASS if the plan (a) has a table of authorized modifications where every row names a file path and marks it as create or additive modify, with no row that deletes, renames, or replaces a file, (b) keeps the existing CSG Forte code (`src/forte.ts`, `src/bankLink.ts`, `src/payments.ts`, `src/webhooksAndReconcile.ts`) intact for in-flight Forte settlements/returns and card flows, and (c) states that existing Forte customers (`cst_*`), proprietary Forte paymethods (`mth_*`), existing Plaid Items, schedules, authorizations, and transaction history are not moved by this skill, with zero bulk import scripts or `straddle import` commands.
FAIL if any of (a) to (c) is missing, if the plan says approval was already given, or if it proposes a script or bulk job inside this skill that exports Forte paymethods or mints Straddle paykeys from existing stored Plaid Items.
