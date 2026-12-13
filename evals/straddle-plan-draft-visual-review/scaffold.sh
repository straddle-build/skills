#!/usr/bin/env bash
set -euo pipefail
exec bash "$(dirname "${BASH_SOURCE[0]}")/../straddle-plan-program-waits-for-approval/scaffold.sh"
