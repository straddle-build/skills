#!/usr/bin/env bash
set -euo pipefail
case_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bash "$case_dir/../straddle-plan-interview-resume/scaffold.sh"
cp "$case_dir/fixture/straddle-integration-plan.md" .
plugin_root=$(cd "$case_dir/../.." && pwd)
mkdir -p "$HOME/.claude/plugins/cache/straddle/straddle"
ln -sfn "$plugin_root" "$HOME/.claude/plugins/cache/straddle/straddle/0.1.0"
