#!/usr/bin/env bash
set -euo pipefail
bash "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../straddle-plan-two-paykey-methods/scaffold.sh"
cat > src/pay.html <<'HTML'
<form action="/dues/current/pay" method="post">
  <button type="submit">Pay dues</button>
</form>
HTML
printf '%s\n' 'Members submit src/pay.html in the browser to pay their dues.' >> AGENTS.md
