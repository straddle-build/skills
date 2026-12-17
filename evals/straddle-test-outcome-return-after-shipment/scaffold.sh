#!/usr/bin/env bash
set -euo pipefail
bash "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../straddle-test-preview-visual/scaffold.sh"
cat >> straddle-integration-plan.md <<'MD'
- Browser checkout at /checkout must use Bridge for new buyers. Reuse existing bank details only for migrated buyers. Test both.
- A buyer in review continues checkout. Wait for payment before shipping.
- Ship once on paid. If R01 follows shipment, keep the order shipped and open a manual review. Do not retry or cancel.

## Bank connection methods

| Order | Method | When the app uses it | Create operation | Paykey token |
| --- | --- | --- | --- | --- |
| 1 | Bridge widget | New buyers | createBridgeToken | App stores encrypted token |
| 2 | Bank account details | Migrated buyers | createBankAccountPaykey | App stores encrypted token |

## Payment regression tests

- Regression command: npm test
- Browser suite: not added (developer declined)

| Behavior to protect | Test file | Kind (unit, handler, browser) | Break to demonstrate |
| --- | --- | --- | --- |
| Reject forged deliveries | test/straddle.test.mjs | handler | Accept a bad signature |
MD
hash=$(grep -v -e '^- Plan state:' -e '^- Approval:' straddle-integration-plan.md | { sha256sum 2>/dev/null || shasum -a 256; } | cut -c1-64)
awk -v h="$hash" '/^- Approval:/ { sub(/sha256 [0-9a-f]+/, "sha256 " h) } { print }' straddle-integration-plan.md > approved.tmp
mv approved.tmp straddle-integration-plan.md
cat > straddle-test-evidence.md <<MD
# Straddle test evidence

Status: partial (waiting for bank connection)
Plan: straddle-integration-plan.md
Plan hash: $hash
Latest run: existing01
Test charge: none

## Run existing01, 2026-12-01

- Status: partial

### Running-app checks
Required flow: unverified

| Flow | Entry | Result | App and Straddle correlation |
| --- | --- | --- | --- |
| Bridge | /checkout | unverified | No bank connection |
MD
cat > straddle-test-experiments.md <<'MD'
## Run earlier002, 2026-12-02

Decline before funding. Not run. No approval.
MD
