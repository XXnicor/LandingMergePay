# Workflow — Session Start & Inicialização

## Objetivo

Construir o **mínimo estado operacional confiável** antes de qualquer ação ou edição.

## 1. Entrada

- Tarefa atual ou `specs/<task>/task.md` (se tarefa persistente);
- `00-operating-contract.md`;
- `routing.md`.

## 2. Processo de Inicialização

### Passo 1: Workspace & Git Status
```bash
git branch --show-current
git status --short
git log -1 --oneline
```
Identifique alterações preexistentes do usuário. Nunca as reverta ou sobrescreva.

### Passo 2: Verificação de Continuidade & Memória do Projeto (`ai-memory`)
1. Se a tarefa persistente já possuir `specs/<task>/task.md` (ou `progress.md`), leia o checkpoint antes de fazer qualquer discovery redundante:
   - Confirme o estado atual e fatos já `OBSERVED`;
   - Confirme os testes já executados e oráculos verdes;
   - Identifique a próxima ação concreta.
2. Em tarefas novas não triviais (`MEDIUM`/`HIGH`, `BUGFIX`, `ARCHITECTURE`), leia `workspace` e `project` em `.ai-memory.toml` e consulte `memory_query` (no servidor MCP `ai-memory`) para recuperar decisões passadas, ADRs e *gotchas* do domínio afetado antes de explorar o repositório do zero.

### Passo 3: Classificação de Risco & Roteamento
Classifique a tarefa:
- **Tipo:** `BUGFIX | FEATURE | REFACTOR | SECURITY | ARCHITECTURE | AUDIT`;
- **Risco:** `LOW | MEDIUM | HIGH | CRITICAL`;
- **Superfície:** `KNOWN_SURFACE | UNCERTAIN_SURFACE`;
- **Reversibilidade:** `EASY | MODERATE | HARD`.

Consulte `routing.md` para selecionar o workflow principal.

### Passo 4: Carga Progressiva de Contexto
Leia estritamente:
- Arquivos/símbolos diretamente afetados;
- Policy canônica relacionada ao risco (ex.: `policies/security.md` para auth/dados);
- Snapshots em `generated/` apenas quando necessário.

## 3. Saída Padronizada
```text
STATE: READY | BLOCKED | NEEDS_DECISION
TYPE:
RISK:
SURFACE:
REVERSIBILITY:
WORKFLOW:
PREEXISTING_CHANGES:
NEXT_ACTION:
```
