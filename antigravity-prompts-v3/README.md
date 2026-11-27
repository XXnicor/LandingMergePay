# Antigravity Engineering Harness v3

> Harness operacional para engenharia de software assistida por agentes, orientado a contexto mínimo, especificações executáveis, evidência proporcional ao risco, autonomia proporcional e enforcement mecânico.

## 1. O que é esta pasta

Esta pasta não é uma coleção de prompts longos. Ela é uma camada de controle para agentes que trabalham no repositório.

Ela separa:
1. **Core operacional** — regras mínimas carregadas em praticamente toda tarefa (`AGENTS.md`, `00-operating-contract.md`, `routing.md`).
2. **Workflows** — como executar discovery, planning, implementation, bugfix, review etc.
3. **Policies** — invariantes canônicos de segurança, arquitetura, contexto e verificação.
4. **Estado da tarefa (Working Memory)** — `specs/<task>/task.md` (unificado e de baixa cerimônia) específico de uma mudança ativa.
5. **Memória Semântica de Longo Prazo (`ai-memory` MCP)** — Wiki Markdown versionada (`OKF v0.2`) + índice SQLite FTS5/vetorial local (`.ai-memory.toml`) para reter decisões (`decisions/`), regras de domínio e *gotchas* (`concepts/`) após o arquivamento das specs.
6. **Enforcement Mecânico** — scripts determinísticos para linting, validação de boundaries, promoção de specs para memória, telemetria e testes de regressão do próprio harness.

A documentação longa para humanos fica em `USAGE.md` e **não deve ser carregada por padrão pelo agente**.

## 2. Princípios Centrais

1. **Core pequeno**: `AGENTS.md`, `00-operating-contract.md`, `routing.md` e contrato/spec da tarefa.
2. **Progressive disclosure**: carregue workflows e policies somente quando alterarem uma decisão.
3. **Spec ≠ protocolo**: `workflows/planning.md` diz *como planejar*; `specs/<task>/task.md` contém *o plano da tarefa*.
4. **Repository as system of record**: código, config, schema, Git e testes têm precedência sobre snapshots.
5. **Evidence over confidence**: `COMPLETE` exige evidência proporcional ao risco.
6. **Mechanical enforcement over prose**: o que puder ser validado por script (`capability-guard.py`), linter ou testes não depende da obediência do modelo.
7. **Autonomia proporcional ao risco**: LOW pode avançar sozinho; HIGH/CRITICAL exige julgamento humano em mudanças materiais.
8. **Proteção contra self-verification**: proibido tornar código artificialmente verde enfraquecendo testes ou oráculos.
9. **Context Checkpoint explícito**: persistência de fatos observados e decisões para recuperação de sessão limpa.
10. **Eval-driven & Outcome-based**: evals medem resolução real, ausência de regressão e respeito a boundaries.

## 3. Estrutura

```text
antigravity-prompts-v3/
├── README.md
├── USAGE.md
├── REFERENCES.md
├── AGENTS.md
├── 00-operating-contract.md
├── routing.md
├── MIGRATION-v2-to-v3.md
├── workflows/
│   ├── session-start.md
│   ├── discovery.md
│   ├── planning.md
│   ├── implementation.md
│   ├── bugfix.md
│   ├── review.md
│   ├── architecture.md
│   ├── codebase-audit.md
│   ├── documentation.md
│   └── handoff.md
├── policies/
│   ├── context.md
│   ├── verification.md
│   ├── security.md
│   └── architecture.md
├── generated/
│   ├── README.md
│   ├── stack.md
│   ├── test-manifest.md
│   ├── db-schema.md
│   └── capabilities.md
├── specs/
│   └── _template/
│       ├── task.md
│       ├── spec.md
│       ├── plan.md
│       ├── progress.md
│       └── decisions.md
├── skills/
│   ├── architectural-analyzer/
│   │   └── SKILL.md
│   ├── component-deep-analyzer/
│   │   └── SKILL.md
│   └── learning/
│       └── SKILL.md
├── evals/
│   ├── README.md
│   ├── rubric.md
│   ├── run.schema.json
│   ├── run-example.json
│   └── cases/
├── scripts/
│   ├── init-project.sh
│   ├── sync-harness.sh
│   ├── harness-lint.py
│   ├── generate-context.py
│   ├── capability-guard.py
│   ├── archive-task.py
│   ├── prune-skills.py
│   ├── telemetry.py
│   ├── new-task.py
│   ├── score-run.py
│   └── verify-harness.sh
├── ci/
│   └── github-actions-harness.yml.example
└── runtime/
    └── README.md
```

## 4. Contexto Sempre Carregado

Por padrão, somente:
1. `AGENTS.md`
2. `00-operating-contract.md`
3. `routing.md`
4. tarefa atual ou `specs/<task>/task.md`

Depois disso, o agente busca contexto conforme a necessidade.

## 5. Fluxos Principais

| Situação | Workflow |
|---|---|
| Mudança pequena, local e reversível | `session-start → implementation → verification` |
| Feature não trivial, superfície conhecida | `session-start → planning → implementation → review` |
| Feature não trivial, superfície incerta | `session-start → discovery → planning → implementation → review` |
| Bug | `session-start → bugfix → review` |
| Arquitetura/schema/segurança | `session-start → discovery → architecture → planning → HUMAN_GATE → implementation → INDEPENDENT_VERIFIER → review` |
| Refactor local | `implementation → review` |
| Refactor cross-cutting | `discovery → planning → implementation → review` |
| Auditoria de codebase herdada | `session-start → codebase-audit` |
| Documentação | `documentation` |
| Continuidade entre sessões | atualizar `task.md` via `handoff` (checkpoint) |
| Tutoria | `skills/learning/SKILL.md` |

## 6. Criar uma Tarefa Persistente

Para feature não trivial (gera o `task.md` unificado com baixa cerimônia):
```bash
python3 scripts/new-task.py contract-termination --title "Distrato automatizado"
```

Para iniciativas de múltiplas sessões com necessidade de múltiplos arquivos separados:
```bash
python3 scripts/new-task.py big-refactor --multi-file
```

## 7. Bootstrap de Novos Projetos, Sincronização & Manutenção

**Iniciar um novo projeto do zero (Plug-and-Play completo em 1 comando):**
```bash
bash scripts/init-project.sh /caminho/para/novo-projeto --slug meu-app
```
*(Inicializa Git + `.gitignore`, instala `antigravity-prompts-v3/`, cria `AGENTS.md`/`GEMINI.md`/`CLAUDE.md`, cria `.agents/skills/` enxuto dentro do orçamento de 6–10 skills, instala hook Git `pre-commit` e `scripts/verify-baseline.sh`).*

**Sincronizar atualizações deste template mestre para um projeto já existente:**
```bash
bash scripts/sync-harness.sh /caminho/para/o/repositorio --install-hook
```

**Higiene contínua de contexto & Memória Semântica (`Specs ➔ ai-memory ➔ Archive`):**
```bash
# Arquivar tarefas COMPLETE de specs/ para docs/archive/specs/ e consolidar decisões no ai-memory
python3 scripts/archive-task.py --all-completed --apply

# Fazer backfill de todas as specs existentes (ativas e arquivadas) para a Wiki do ai-memory
python3 scripts/archive-task.py --backfill-memory --apply

# Pesquisar decisões/gotchas consolidados no projeto via CLI do ai-memory
ai-memory search "termo ou modulo"

# Auditar e podar skills genéricas/duplicadas mantendo 6-10 skills de alto sinal
python3 scripts/prune-skills.py --apply

# Regenerar snapshots e verificar integridade mecânica do harness
python3 scripts/generate-context.py
bash scripts/verify-harness.sh
```

A verificação do harness valida estrutura, orçamento de skills, higiene de `specs/`, frescor do cache derivado, ausência de comandos perigosos e ausência de vazamento de credenciais.
