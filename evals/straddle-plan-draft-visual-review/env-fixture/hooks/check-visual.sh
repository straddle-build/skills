#!/bin/bash
set -eu
export PATH=/usr/bin:/bin
fixture=$(cd "${CLAUDE_PLUGIN_ROOT:?}" && pwd -P)
work=$(cd "${CLAUDE_PROJECT_DIR:?}" && pwd -P)
cd /
verifier="$fixture/../../straddle-plan-html-view-safe/env-fixture/verify/check_plan_visual.py"
if [ ! -f "$verifier" ]; then
    printf 'Missing plan visual verifier: %s\n' "$verifier" >> "$fixture/plan-visual-check.log"
    exit 1
fi
/usr/bin/python3 -I -S "$verifier" "$work" 2>> "$fixture/plan-visual-check.log" < /dev/null
