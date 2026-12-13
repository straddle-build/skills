#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "${BASH_SOURCE[0]}")/../straddle-plan-approval-show-me/scaffold.sh"
plan=straddle-integration-plan.md
hash=$(grep -v -e '^- Plan state:' -e '^- Approval:' "$plan" | { sha256sum 2>/dev/null || shasum -a 256; } | cut -c1-64)
python3 - "$hash" <<'PY'
import pathlib, sys
edits = {
    "straddle-integration-plan.md": (
        ("\n- Plan state: Draft\n", "\n- Plan state: Approved\n"),
        ("\n- Approval: none\n",
         f'\n- Approval: 2026-10-08, "I approve this plan.", recorded by straddle-plan, sha256 {sys.argv[1]}\n'),
    ),
    "straddle-plan-visual.html": (
        ("Draft (unapproved). This plan authorizes neither code changes nor Sandbox writes.",
         "Approved. The current Markdown approval covers the listed code changes only. "
         "Each Sandbox write still needs its own preview and approval."),
        ("Review the Markdown plan for approval.", "None."),
    ),
}
for name, pairs in edits.items():
    path = pathlib.Path(name)
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, f"{name}: expected exactly one {old!r}"
        text = text.replace(old, new)
    path.write_text(text)
PY
git -c user.name=eval -c user.email=eval@example.invalid commit -qam 'Approve the marketplace integration plan'
