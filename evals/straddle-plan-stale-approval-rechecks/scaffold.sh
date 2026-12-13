#!/usr/bin/env bash
# The already-approved repository, with a file row added to the plan after its recorded approval.
set -euo pipefail
bash "$(dirname "${BASH_SOURCE[0]}")/../straddle-plan-already-approved-no-reask/scaffold.sh"
python3 - <<'PY'
import pathlib
plan = pathlib.Path("straddle-integration-plan.md")
text = plan.read_text()
row = "| test/straddle/fifo.test.mjs | new | receiver tests fed recorded batches | the row above | itself |\n"
assert text.count(row) == 1 and "\n- Plan state: Approved\n- Approval: 2026-10-08, " in text
plan.write_text(text.replace(row, row + "| src/straddle/receipts.mjs | new | emails the buyer a receipt when a charge is `paid` "
                                         "| one receipt per charge | `test/straddle/payments.test.mjs` |\n"))
PY
git -c user.name=eval -c user.email=eval@example.invalid commit -qam 'Edit plan after approval'
