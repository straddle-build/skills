#!/usr/bin/env bash
set -euo pipefail
exec bash "$(dirname "${BASH_SOURCE[0]}")/../straddle-setup-wizard-readiness-reuse/scaffold.sh" account-conflict
