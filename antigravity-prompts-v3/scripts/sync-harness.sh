#!/usr/bin/env bash
# ==============================================================================
# Antigravity Harness v3 — Target Repository Synchronizer & Drift Checker
# ==============================================================================
# Modes:
#   bash scripts/sync-harness.sh <target-repo-or-harness-dir> [--install-hook]
#   bash scripts/sync-harness.sh <target-repo-or-harness-dir> --check
# ==============================================================================

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MASTER_ROOT="$(cd "$HERE/.." && pwd)"

if [ $# -lt 1 ]; then
  echo "Usage: bash scripts/sync-harness.sh <target-repo-or-harness-dir> [--install-hook | --check]"
  exit 1
fi

TARGET_ARG="$(realpath "$1")"
MODE_FLAG="${2:-}"

if [ "$(basename "$TARGET_ARG")" = "antigravity-prompts-v3" ]; then
  TARGET_HARNESS="$TARGET_ARG"
  TARGET_REPO="$(dirname "$TARGET_ARG")"
else
  TARGET_REPO="$TARGET_ARG"
  TARGET_HARNESS="$TARGET_REPO/antigravity-prompts-v3"
fi

if [ "$MASTER_ROOT" = "$TARGET_HARNESS" ]; then
  echo "ERROR: Master root and target harness are the same directory."
  exit 1
fi

ROOT_DOCS=(00-operating-contract.md AGENTS.md MIGRATION-v2-to-v3.md README.md REFERENCES.md routing.md USAGE.md)
CANONICAL_DIRS=(ci evals policies scripts skills workflows)

MASTER_SHA="$(git -C "$MASTER_ROOT" rev-parse --short HEAD 2>/dev/null || echo "unknown")"
MASTER_DIRTY="clean"
if [ -n "$(git -C "$MASTER_ROOT" status --porcelain 2>/dev/null || true)" ]; then
  MASTER_DIRTY="modified"
fi

# ------------------------------------------------------------------------------
# Read-only Drift Check Mode (--check)
# ------------------------------------------------------------------------------
if [ "$MODE_FLAG" = "--check" ]; then
  if [ ! -d "$TARGET_HARNESS" ]; then
    echo "HARNESS_SYNC_CHECK=MISSING target=$TARGET_HARNESS"
    exit 1
  fi

  DRIFT=()
  for f in "${ROOT_DOCS[@]}"; do
    if [ -f "$MASTER_ROOT/$f" ]; then
      if [ ! -f "$TARGET_HARNESS/$f" ] || ! cmp -s "$MASTER_ROOT/$f" "$TARGET_HARNESS/$f"; then
        DRIFT+=("$f")
      fi
    fi
  done

  for dir in "${CANONICAL_DIRS[@]}" "specs/_template"; do
    if [ -d "$MASTER_ROOT/$dir" ]; then
      if [ ! -d "$TARGET_HARNESS/$dir" ]; then
        DRIFT+=("$dir/")
      else
        while IFS= read -r line; do
          [ -n "$line" ] && DRIFT+=("$dir: $line")
        done < <(diff -rq -x "__pycache__" -x "*.pyc" "$MASTER_ROOT/$dir" "$TARGET_HARNESS/$dir" || true)
      fi
    fi
  done

  if [ -f "$TARGET_HARNESS/.harness-version" ]; then
    INSTALLED_VER="$(tr '\n' ' ' < "$TARGET_HARNESS/.harness-version" | sed 's/ *$//')"
  else
    INSTALLED_VER="unversioned"
  fi

  if [ "${#DRIFT[@]}" -gt 0 ]; then
    echo "HARNESS_SYNC_CHECK=OUT_OF_SYNC target=$TARGET_HARNESS installed=[$INSTALLED_VER] master=${MASTER_SHA}(${MASTER_DIRTY})"
    for item in "${DRIFT[@]:0:20}"; do
      echo "  DRIFT: $item"
    done
    if [ "${#DRIFT[@]}" -gt 20 ]; then
      echo "  ... +$(( ${#DRIFT[@]} - 20 )) more differences"
    fi
    exit 1
  fi

  echo "HARNESS_SYNC_CHECK=IN_SYNC target=$TARGET_HARNESS installed=[$INSTALLED_VER]"
  exit 0
fi

# ------------------------------------------------------------------------------
# Apply Synchronization Mode
# ------------------------------------------------------------------------------
mkdir -p "$TARGET_HARNESS"

# 1. Copy root canonical documents
for f in "${ROOT_DOCS[@]}"; do
  if [ -f "$MASTER_ROOT/$f" ]; then
    cp -f "$MASTER_ROOT/$f" "$TARGET_HARNESS/$f"
  fi
done

# 2. Sync canonical directories (preserving target specs/ and runtime/telemetry.jsonl)
for dir in "${CANONICAL_DIRS[@]}"; do
  if [ -d "$MASTER_ROOT/$dir" ]; then
    mkdir -p "$TARGET_HARNESS/$dir"
    cp -rf "$MASTER_ROOT/$dir/." "$TARGET_HARNESS/$dir/"
  fi
done

# 3. Sync specs/_template without touching active task specs
mkdir -p "$TARGET_HARNESS/specs/_template"
cp -rf "$MASTER_ROOT/specs/_template/." "$TARGET_HARNESS/specs/_template/"

# 4. Sync runtime README without overwriting telemetry.jsonl
mkdir -p "$TARGET_HARNESS/runtime"
if [ -f "$MASTER_ROOT/runtime/README.md" ]; then
  cp -f "$MASTER_ROOT/runtime/README.md" "$TARGET_HARNESS/runtime/README.md"
fi

# 5. Clean up any Python cache copied & ensure executable permissions
find "$TARGET_HARNESS/scripts" -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
chmod +x "$TARGET_HARNESS/scripts/"*.py "$TARGET_HARNESS/scripts/"*.sh 2>/dev/null || true

# 6. Stamp auditable .harness-version lock metadata
cat > "$TARGET_HARNESS/.harness-version" <<EOF
harness=antigravity-prompts-v3
master_commit=${MASTER_SHA}
master_tree=${MASTER_DIRTY}
synced_at=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
EOF

# 7. Ensure .ai-memory.toml scope marker exists in target repository root
if [ "$TARGET_REPO" != "$MASTER_ROOT" ] && [ ! -f "$TARGET_REPO/.ai-memory.toml" ]; then
  REPO_SLUG="$(basename "$TARGET_REPO" | tr '[:upper:]_' '[:lower:]-' | tr -cd 'a-z0-9-')"
  cat > "$TARGET_REPO/.ai-memory.toml" <<EOF
# ai-memory project scope marker (Option 1: MCP Semantic & Episodic Memory)
workspace = "default"
project = "${REPO_SLUG}"
project_strategy = "repo-root"
EOF
  echo "AI_MEMORY_MARKER=CREATED ($TARGET_REPO/.ai-memory.toml -> default/${REPO_SLUG})"
fi

# 8. Optionally install non-destructive git pre-commit capability guard hook
if [ "$MODE_FLAG" = "--install-hook" ] && [ -d "$TARGET_REPO/.git" ]; then
  HOOK_FILE="$TARGET_REPO/.git/hooks/pre-commit"
  if [ ! -f "$HOOK_FILE" ]; then
    cat > "$HOOK_FILE" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
REPO_ROOT="$(git rev-parse --show-toplevel)"
if [ -f "$REPO_ROOT/antigravity-prompts-v3/scripts/capability-guard.py" ]; then
  python3 "$REPO_ROOT/antigravity-prompts-v3/scripts/capability-guard.py" --staged
fi
EOF
    chmod +x "$HOOK_FILE"
    echo "PRE_COMMIT_HOOK=INSTALLED ($HOOK_FILE)"
  else
    echo "PRE_COMMIT_HOOK=SKIPPED (already exists at $HOOK_FILE)"
  fi
fi

# 9. Regenerate context and verify harness in target
bash "$TARGET_HARNESS/scripts/verify-harness.sh"
echo "HARNESS_SYNC=PASS target=$TARGET_HARNESS version=${MASTER_SHA}(${MASTER_DIRTY})"
