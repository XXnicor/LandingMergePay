# AGENTS.md — Mapa Operacional do Repositório

Este arquivo é um **mapa**, não uma enciclopédia. Carregue somente o contexto estritamente necessário para decidir e executar a próxima ação segura.

## 1. Core Obrigatório Inicial
Antes de agir em qualquer tarefa, leia apenas:
- `00-operating-contract.md` (invariantes, estados, risco, gates e conclusão)
- `routing.md` (seleção de workflow, cerimônia de specs e uso de subagentes)
- Tarefa atual ou `specs/<task>/task.md` (se existir)

Não carregue todos os workflows ou policies por reflexo.

## 2. Ordem de Aquisição de Contexto (Progressive Disclosure)
1. Tarefa atual (`task.md` se persistente);
2. Memória semântica via MCP `ai-memory` (`memory_query` escopado com `workspace` e `project` de `.ai-memory.toml`) em tarefas não triviais;
3. Workspace Git (`git status --short`) e símbolos/arquivos diretamente envolvidos;
4. Workflow principal selecionado pelo `routing.md`;
5. Policy materialmente relevante para o risco identificado;
6. Snapshots derivados em `generated/` (`generate-context.py` — cache de baixa autoridade);
7. **Código vivo e Git sempre prevalecem** sobre documentação estática, caches ou memória histórica.

## 3. Workflows sob Demanda (`workflows/`)
- `session-start.md`: Inicialização, workspace, memória e classificação.
- `discovery.md`: Investigação focal read-only de código e boundaries.
- `planning.md`: Unidades `MODIFY`/`CREATE`, oráculos, gates de schema e rollbacks.
- `implementation.md`: Mudança mínima, testes incrementais e poda pós-verde.
- `bugfix.md`: Diagnóstico causal e correção de não-regressão.
- `review.md`: Review adversarial read-only e tentativa de falsificação.
- `architecture.md`: Desenho arquitetural e ADR.
- `codebase-audit.md`: Engenharia reversa macro/micro de código legado.
- `documentation.md`: Sincronização factual com o código.
- `handoff.md`: Context checkpoint, retomada e promoção para `ai-memory`.

## 4. Policies Canônicas (`policies/`)
Carregue somente quando alterarem uma decisão:
- `security.md`: Least privilege, tenant isolation/RLS, auth e secrets.
- `architecture.md`: Repository-first, inline-first, schema-first e SQL declarativo.
- `context.md`: Cut test, orçamento de 6–10 skills em `.agents/skills/` e higiene de `specs/`.
- `verification.md`: Pirâmide de evidência, gates determinísticos e defesa contra falsos-verdes.

## 5. Higiene Contínua
- Mantenha `specs/` restrito a tarefas ativas; ao concluir (`COMPLETE`), promova decisões/gotchas ao `ai-memory` e arquive via `scripts/archive-task.py --all-completed --apply`.
- Registre telemetria de fechamento via `scripts/telemetry.py`.
