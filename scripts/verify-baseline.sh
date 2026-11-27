#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."
REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "$REPO_ROOT"

FAIL=0

for req in ".env" "node_modules/"; do
  if ! grep -qF "$req" .gitignore 2>/dev/null; then
    echo "[FAIL] .gitignore missing required pattern: $req"
    FAIL=1
  fi
done

TRACKED_SECRETS=$(git ls-files | grep -E '(^|/)\.env($|\.)|\.pem$|\.key$|\.cert$' | grep -v '\.example$' || true)
if [ -n "$TRACKED_SECRETS" ]; then
  echo "[FAIL] Prohibited secret/env files tracked in Git:"
  echo "$TRACKED_SECRETS"
  FAIL=1
fi

if [ -n "$(git ls-files)" ]; then
  LEAKED_KEYS=$(git grep -I -E 'BEGIN[ A-Z_-]*PRIVATE KEY|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|ghp_[a-zA-Z0-9]{36}' -- ':!antigravity-prompts-v3/scripts/*' ':!scripts/verify-baseline.sh' || true)
  if [ -n "$LEAKED_KEYS" ]; then
    echo "[FAIL] Suspected credentials detected in tracked files:"
    echo "$LEAKED_KEYS"
    FAIL=1
  fi
fi

bash "$REPO_ROOT/antigravity-prompts-v3/scripts/verify-harness.sh"

if [ "$FAIL" -ne 0 ]; then
  echo "BASELINE_VERIFY=FAIL"
  exit 1
fi
echo "BASELINE_VERIFY=PASS"
