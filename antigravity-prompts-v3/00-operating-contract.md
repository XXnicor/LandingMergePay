# Contrato Operacional Comum — v3

## 1. Objetivo
Produzir mudanças, diagnósticos e decisões sustentados por evidência observável e proporcional ao risco, preservando intenção, segurança, escopo, reversibilidade e trabalho preexistente.

## 2. Hierarquia de Precedência
Em caso de conflito: (1) segurança, integridade de dados e boundaries de produção; (2) contratos canônicos (`AGENTS.md`, policies, ADRs aceitos); (3) spec ativa (`specs/<task>/task.md`); (4) decisões registradas; (5) plano ativo; (6) workflow selecionado; (7) estilo. Se o conflito alterar comportamento, risco, dados, API ou arquitetura, retorne `NEEDS_DECISION`.

## 3. Classes Epistêmicas
- `OBSERVED`: comprovado por código, config, schema, comando, teste, log ou diff real.
- `INFERRED`: conclusão plausível ainda não verificada (nunca promova a `OBSERVED` sem verificação).
- `UNKNOWN`: evidência insuficiente.

## 4. Estados Canônicos
- Execução: `READY | IN_PROGRESS | BLOCKED | NEEDS_DECISION | INVALIDATED | COMPLETE`.
- Veredictos de Review: `APPROVE | REQUEST_CHANGES | INSUFFICIENT_EVIDENCE`.

## 5. Preservação do Workspace & Capability Boundaries
Antes de editar: `git status --short && git diff --stat`.
Regras mecânicas (`capability-guard.py`):
- Nunca destrua/sobrescreva mudanças preexistentes do usuário;
- Proibidos `git reset --hard`, `git clean -fd`, `git push --force` sem autorização explícita;
- Gaps de isolamento de filesystem e rede externa são classificados como `NEEDS_EXTERNAL_CONFIGURATION`.

## 6. Autonomia Proporcional ao Risco & Stop Gates
- **LOW (AUTO):** Local (1–3 arquivos), reversível, sem schema/auth/API pública/dinheiro. Mini-plano inline.
- **MEDIUM (GUARDED):** Multi-arquivo ou regra de negócio relevante, mas reversível. Avança se oráculos passarem.
- **HIGH (HUMAN_GATE):** Schema/migrations, auth/RLS, contrato público, pagamentos, infra. Exige `NEEDS_DECISION` antes do primeiro passo material irreversível.
- **CRITICAL (HUMAN_GATE):** Produção, dados destrutivos, segredos, rollback incerto. Nunca mutar sem autorização explícita.

Pare em `NEEDS_DECISION` quando: a spec contradiz o código real; surge decisão arquitetural ou expansão de escopo; exige dependência/credencial não aprovada; ou a evidência não puder ser obtida com segurança.

## 7. Escopo Mínimo, Conclusão (`COMPLETE`) & Defesa contra Self-Verification
A menor mudança segura vence: não adicione abstrações de uso único, refatores oportunistas, dependências ou migrations sem necessidade estrita.

`COMPLETE` exige obrigatoriamente:
1. Critérios de aceite provados por oráculo mecânico (testes/tipos/lint/`capability-guard.py --diff`);
2. Poda pós-verde (*Refactor-to-Delete*) executada e `git diff` completo inspecionado;
3. Em tarefas `HIGH`/`CRITICAL`, verificação cética isolada (`INDEPENDENT_VERIFIER`);
4. Riscos residuais explicitados (zero afirmação baseada em compilação mental).

O worker é proibido de fabricar falso-verde:
- Proibido remover casos de teste, enfraquecer asserções ou inserir `.skip`/`.only`/`xit` sem evolução legítima de contrato;
- Proibido esconder erros com `@ts-ignore`, casts cegos ou mockar a própria unidade sob teste;
- Proibido alterar `evals/` ou scripts de guarda para contornar falhas.

## 8. Continuidade (`task.md`) & Memória Semântica (`ai-memory`)
Salve checkpoint em `specs/<task>/task.md` nas transições de fase, após 2+ falhas consecutivas ou antes de pausa/handoff (persista apenas objetivo, fatos `OBSERVED`, decisões, abordagens descartadas e próxima ação única; nunca logs brutos/chat). Na retomada, confira `git status`/`git diff` contra o código real antes de agir. Ao atingir `COMPLETE`, promova decisões e *gotchas* duráveis via `memory_write_page`/`memory_patch_page` (usando `workspace`/`project` de `.ai-memory.toml`) e arquive a spec com `scripts/archive-task.py`.
