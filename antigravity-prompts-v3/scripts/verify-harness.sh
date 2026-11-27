#!/usr/bin/env bash
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"

# 1. Structure & Token Lint
python3 "$HERE/harness-lint.py"

# 2. Context Generation & Freshness Verification
python3 "$HERE/generate-context.py"
python3 "$HERE/generate-context.py" --check-freshness

# 3. Mechanical Capability Guard & Self-Verification Defense (+ Deterministic Unit Suite)
python3 "$HERE/capability-guard.py" --diff
python3 "$HERE/test-harness-guards.py"

# 4. Validate JSON files
python3 - "$ROOT" <<'PY'
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
for p in root.rglob("*.json"):
    json.loads(p.read_text(encoding="utf-8"))
print("JSON_VALIDATION=PASS")
PY

# 5. Final Lint Pass
python3 "$HERE/harness-lint.py"

echo "HARNESS_VERIFY=PASS"
