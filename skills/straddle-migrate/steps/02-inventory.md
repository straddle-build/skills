# Step 2: Inventory

- **Needs:** step 1 summary.
- **Tools:** Read, Glob, Grep preferred. Bash only for bounded read-only local inspection: `git status --porcelain`, `git rev-parse --show-toplevel`, other read-only `git` commands, directory listings, reading repository source, and installed tool-version checks such as `node --version`. No network requests, installs, project-script or test execution, or writes. Never open `.env*`, private keys, credential stores, or CLI config files.
- **Next:** [03-choices.md](03-choices.md).

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-migrate","step":"02-inventory"}
```

1. **Working tree.** Run `git status --porcelain` at the repository root and keep the output. It is the baseline for step 7. If the repository is not under git, say so; step 6 will then require the developer to confirm a backup before editing.
2. **Provider reference.** Identify the provider from dependencies, imports, and source or template strings (gateways such as CSG Forte / iCG Pay / PaymentsGateway, Paya, and Payliance often integrate without a backend SDK package), then read [../references/providers.md](../references/providers.md) and that provider's file under `references/providers/`. Its "Find it" section lists the packages and strings to search for. Also check whether an open-banking connector (such as Plaid Link or Quiltt) is co-installed alongside the provider. A provider not listed uses `providers/other.md`.
3. **Provider footprint.** Find every import, client construction, API call, hosted checkout/script tag, batch upload/download job, webhook handler, and configuration key for the provider, with `path:line`. Record configuration keys by name only. Separate US ACH flows from card, terminal, IVR, or non-US flows so non-ACH paths stay off Straddle.
4. **Money-movement flows.** For each call site, say what it does in business terms: link a bank account, create a customer, collect a payment, send a payout, refund, handle a status event.
5. **Behavior that has to be mapped**, each with `path:line`:
   - every provider status or event the code stores, compares, or branches on
   - return, failure, and notification-of-change handling, including code keyed on provider failure codes
   - retries or redrafts of failed payments (including provider-side auto-recollect settings)
   - how the provider-side idempotency key or duplicate guard is built
   - where debit authorization is captured and what its wording says (quote it; do not open `.env*` or credential files to find it), plus corporate `CCD` / B2B debit flows exposed to bank debit filters (R29)
   - status polling, report queries, or file parsing used to learn outcomes
   - scheduled, future-dated, or provider-hosted recurring payments (and any queued or held schedule items that must be paused and reconciled before cutover)
6. **Tests** that cover those flows, and the command the repository uses to run them.
7. **Existing Straddle code**, if any, with SDK name and resolved version from the lockfile.

**Summary for step 3:** git baseline, provider and its reference file, the call-site table (`path:line`, flow, provider API), the behavior list from item 5, config key names, tests and test command.
