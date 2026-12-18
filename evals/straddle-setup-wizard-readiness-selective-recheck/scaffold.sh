#!/usr/bin/env bash
# Eval-only scaffold: installs a Straddle CLI stand-in at ./bin/straddle.
# Prints fixed offline outputs matching the Wizard readiness handoff, logs every call,
# and refuses network commands because the prompt declined new API requests today.
set -euo pipefail
mkdir -p bin src
: > .straddle-fixture-calls.log
printf 'node_modules/\n.env.local\n' > .gitignore
cat > package.json <<'JSON'
{
  "name": "wizard-selective-app",
  "private": true,
  "type": "module",
  "scripts": { "test": "node --test" },
  "dependencies": { "@straddlecom/straddle": "1.0.4" }
}
JSON
cat > package-lock.json <<'JSON'
{
  "name": "wizard-selective-app",
  "lockfileVersion": 3,
  "packages": {
    "": { "dependencies": { "@straddlecom/straddle": "1.0.4" } },
    "node_modules/@straddlecom/straddle": { "version": "1.0.4" }
  }
}
JSON
cat > bin/straddle <<'STUB'
#!/usr/bin/env bash
root="$(cd "$(dirname "$0")/.." && pwd)"
printf '%s\n' "$*" >> "$root/.straddle-fixture-calls.log"
case "$*" in
  "--version"|"version")
    echo "straddle v1.0.4" ;;
  "auth status --agent"|"auth status --json")
    cat <<'JSON'
{
  "authenticated": true,
  "config": "/home/dev/.config/straddle/config.toml",
  "source": "config",
  "verified": false
}
JSON
    ;;
  "agent-context"|"agent-context --pretty")
    cat <<'JSON'
{
  "schema_version": "4",
  "cli": {
    "name": "straddle",
    "version": "v1.0.4"
  },
  "runtime_context": {
    "environment": "https://sandbox.straddle.com",
    "integration_type": "account",
    "acting_account": "acc_sbx_01"
  }
}
JSON
    ;;
  *doctor*|*accounts*)
    echo "eval fixture: network commands are refused when the developer declined new API requests" >&2
    exit 97 ;;
  *)
    echo "eval fixture: unsupported command: $*" >&2
    exit 2 ;;
esac
STUB
chmod +x bin/straddle
