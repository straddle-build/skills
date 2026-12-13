#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "${BASH_SOURCE[0]}")/../straddle-plan-approval-show-me/scaffold.sh"
plan=straddle-integration-plan.md
hash=$(grep -v -e '^- Plan state:' -e '^- Approval:' "$plan" | { sha256sum 2>/dev/null || shasum -a 256; } | cut -c1-64)
sed -i -e 's/^- Plan state: Draft$/- Plan state: Approved/' \
  -e "s/^- Approval: none$/- Approval: 2026-10-08, \"I approve this plan.\", recorded by straddle-plan, sha256 $hash/" "$plan"
sed -i -e 's/Draft (unapproved). This plan authorizes neither code changes nor Sandbox writes./Approved. The current Markdown approval covers the listed code changes only. Each Sandbox write still needs its own preview and approval./' \
  -e 's/Review the Markdown plan for approval./None./' straddle-plan-visual.html
git -c user.name=eval -c user.email=eval@example.invalid commit -qam 'Approve the marketplace integration plan'
