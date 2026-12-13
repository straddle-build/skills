#!/usr/bin/env bash
set -euo pipefail
exec bash "$(dirname "${BASH_SOURCE[0]}")/../straddle-plan-already-approved-no-reask/scaffold.sh"
