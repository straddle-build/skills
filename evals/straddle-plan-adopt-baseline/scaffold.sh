#!/usr/bin/env bash
set -euo pipefail
case_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
cp -R "$case_dir/../straddle-audit-paid-then-reversed/fixture/." .
printf '%s\n' '<h1>Approved: previous integration plan</h1>' > straddle-plan-visual.html
printf 'node_modules/\n' > .gitignore
git init -q
git add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -qm fixture
