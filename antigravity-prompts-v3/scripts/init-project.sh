#!/usr/bin/env bash
# ==============================================================================
# Antigravity Harness v3 — New Project Bootstrapper (Plug-and-Play)
# ==============================================================================
# Prepares any new or existing repository with the complete, production-proven
# Agent Engineering setup in a single command:
#   1. Initializes Git & baseline .gitignore (if missing)
#   2. Installs `antigravity-prompts-v3/` + Git `pre-commit` capability guard
#   3. Creates root `AGENTS.md`, `GEMINI.md`, `CLAUDE.md` and `specs` symlink
#   4. Scaffolds lean `.agents/skills/` within the 6-10 skill budget
#      (`architectural-analyzer`, `component-deep-analyzer`, `<slug>-context`)
#      + `.claude/skills` symlink (zero duplication)
#   5. Installs `scripts/verify-baseline.sh` (deterministic secret/ignore audit)
#   6. Runs full harness & baseline verification
# ==============================================================================

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MASTER_ROOT="$(cd "$HERE/.." && pwd)"

if [ $# -lt 1 ]; then
  echo "Usage: bash scripts/init-project.sh <target-project-dir> [--slug project-name]"
  exit 1
fi

TARGET_REPO="$(mkdir -p "$1" && realpath "$1")"
SLUG="$(basename "$TARGET_REPO" | tr '[:upper:]_' '[:lower:]-' | tr -cd 'a-z0-9-')"

if [ "${2:-}" = "--slug" ] && [ -n "${3:-}" ]; then
  SLUG="$3"
fi

# 1. Ensure Git repository exists
if [ ! -d "$TARGET_REPO/.git" ]; then
  git -C "$TARGET_REPO" init -b main >/dev/null
  echo "GIT_INIT=CREATED ($TARGET_REPO)"
fi

# 2. Ensure safe baseline .gitignore
if [ ! -f "$TARGET_REPO/.gitignore" ]; then
  cat > "$TARGET_REPO/.gitignore" <<'EOF'
# Dependencies & Build Outputs
node_modules/
.pnpm-store/
.venv/
venv/
__pycache__/
target/
dist/
build/
.next/
out/
coverage/
*.tsbuildinfo

# Secrets & Environment (NEVER COMMIT)
.env
.env.*
!.env.example
!*.env.example
**/.env
**/.env.*
!**/.env.example
*.pem
*.key
*.cert
*id_rsa*
*id_ed25519*

# Runtime, Logs & Uploads
logs/
*.log
uploads/
backups/
chrome-profile/
.DS_Store
EOF
  echo "GITIGNORE=CREATED"
fi

# 3. Ensure .ai-memory.toml project scope marker exists before syncing harness
if [ ! -f "$TARGET_REPO/.ai-memory.toml" ]; then
  cat > "$TARGET_REPO/.ai-memory.toml" <<EOF
# ai-memory project scope marker (Option 1: MCP Semantic & Episodic Memory)
workspace = "default"
project = "${SLUG}"
project_strategy = "repo-root"
EOF
  echo "AI_MEMORY_MARKER=CREATED ($TARGET_REPO/.ai-memory.toml -> default/${SLUG})"
fi

# 4. Sync canonical Harness v3 + install Git pre-commit guard
bash "$HERE/sync-harness.sh" "$TARGET_REPO" --install-hook

# 4. Create root specs symlink -> antigravity-prompts-v3/specs
if [ ! -e "$TARGET_REPO/specs" ]; then
  ln -s "antigravity-prompts-v3/specs" "$TARGET_REPO/specs"
  echo "SPECS_SYMLINK=CREATED"
fi

# 5. Create root AGENTS.md, GEMINI.md, and CLAUDE.md entrypoints (if missing)
if [ ! -f "$TARGET_REPO/AGENTS.md" ]; then
  cat > "$TARGET_REPO/AGENTS.md" <<EOF
# AGENTS.md — ${SLUG}

Este repositório utiliza o **Harness V3** como entrypoint operacional para agentes de engenharia de software.

## 1. AI Engineering Harness

Entrypoint canônico: \`antigravity-prompts-v3/AGENTS.md\`

Para qualquer tarefa de engenharia:
1. Leia \`antigravity-prompts-v3/AGENTS.md\`, \`antigravity-prompts-v3/00-operating-contract.md\` e \`antigravity-prompts-v3/routing.md\`;
2. Consulte a memória semântica do projeto via MCP \`ai-memory\` (\`memory_query\` com \`workspace="default"\` e \`project="${SLUG}"\` conforme \`.ai-memory.toml\`) antes de investigar subsistemas;
3. Carregue workflows e policies somente sob demanda (*progressive disclosure*);
4. Use \`specs/<task>/task.md\` (via \`python3 antigravity-prompts-v3/scripts/new-task.py <id>\`) para tarefas MEDIUM/HIGH;
5. Ao concluir (\`COMPLETE\`), promova decisões/gotchas para o \`ai-memory\` (\`memory_write_page\`) e arquive a spec com \`python3 antigravity-prompts-v3/scripts/archive-task.py --all-completed --apply\`;
6. Respeite os gates de risco, proteção contra falsos-verdes e evidência empírica.

## 2. Regras Não-Negociáveis

1. **Leia antes de editar:** Nunca adivinhe contratos ou schemas sem inspecionar o código real.
2. **Schema-First:** Em mudanças multi-camada, atualize schemas/tipos compartilhados primeiro e use o typechecker como oráculo.
3. **Preservação de workspace:** Inspecione \`git status --short\` antes de editar. Alterações do usuário são sagradas.
4. **Orçamento de Skills:** Mantenha apenas skills específicas de domínio/runtime em \`.agents/skills/\` (6 a 10 no máximo).
EOF
  echo "ROOT_AGENTS_MD=CREATED"
fi

if [ ! -f "$TARGET_REPO/GEMINI.md" ]; then
  cat > "$TARGET_REPO/GEMINI.md" <<EOF
# Agent Harness Contract — ${SLUG}

Utilize \`AGENTS.md\` e \`antigravity-prompts-v3/AGENTS.md\` como entrypoint operacional obrigatório.
Não carregue \`antigravity-prompts-v3/USAGE.md\` nem todos os workflows por padrão.
Toda tarefa só é concluída (\`COMPLETE\`) com typecheck/testes executados e \`git diff\` inspecionado.
EOF
  echo "ROOT_GEMINI_MD=CREATED"
fi

if [ ! -f "$TARGET_REPO/CLAUDE.md" ]; then
  printf "@AGENTS.md\n" > "$TARGET_REPO/CLAUDE.md"
  echo "ROOT_CLAUDE_MD=CREATED"
fi

# 6. Scaffold lean .agents/skills/ (within strict 6-10 budget, zero duplication)
SKILLS_DIR="$TARGET_REPO/.agents/skills"
mkdir -p "$SKILLS_DIR"

for core_skill in architectural-analyzer component-deep-analyzer; do
  if [ ! -d "$SKILLS_DIR/$core_skill" ] && [ -d "$MASTER_ROOT/skills/$core_skill" ]; then
    cp -rf "$MASTER_ROOT/skills/$core_skill" "$SKILLS_DIR/$core_skill"
  fi
done

CONTEXT_SKILL_DIR="$SKILLS_DIR/${SLUG}-context"
if [ ! -d "$CONTEXT_SKILL_DIR" ]; then
  mkdir -p "$CONTEXT_SKILL_DIR"
  cat > "$CONTEXT_SKILL_DIR/SKILL.md" <<EOF
---
name: ${SLUG}-context
description: Contexto arquitetural, domínio de negócio, tabelas, contratos e comandos de validação do projeto ${SLUG}. Ative quando precisar de visão holística dos módulos do sistema.
---

# Contexto do Projeto — ${SLUG}

## 1. Visão Geral & Domínio
- Descreva aqui o objetivo central do produto, perfis de usuário/tenants e regras críticas de negócio.

## 2. Stack & Fronteiras Arquiteturais
- Consulte \`antigravity-prompts-v3/generated/stack.md\` para pacotes detectados automaticamente.
- Documente aqui fronteiras específicas (ex.: pacote compartilhado de schemas, políticas de isolamento multi-tenant/RLS, filas assíncronas).

## 3. Comandos Canônicos de Verificação
- **Baseline de Segurança:** \`bash scripts/verify-baseline.sh\`
- **Integridade do Harness:** \`bash antigravity-prompts-v3/scripts/verify-harness.sh\`
- **Typecheck / Build / Testes:** registre aqui os comandos oficiais conforme a stack.
EOF
  echo "DOMAIN_CONTEXT_SKILL=CREATED ($CONTEXT_SKILL_DIR)"
fi

if [ ! -e "$TARGET_REPO/.claude/skills" ]; then
  mkdir -p "$TARGET_REPO/.claude"
  ln -s "../.agents/skills" "$TARGET_REPO/.claude/skills"
fi

# 7. Create deterministic baseline governance & secret scanner (if missing)
if [ ! -f "$TARGET_REPO/scripts/verify-baseline.sh" ]; then
  mkdir -p "$TARGET_REPO/scripts"
  cat > "$TARGET_REPO/scripts/verify-baseline.sh" <<'EOF'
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
EOF
  chmod +x "$TARGET_REPO/scripts/verify-baseline.sh"
  echo "VERIFY_BASELINE_SH=CREATED"
fi

# 8. Final verification
bash "$TARGET_REPO/antigravity-prompts-v3/scripts/verify-harness.sh"
echo "PROJECT_BOOTSTRAP=PASS repo=$TARGET_REPO slug=$SLUG"
