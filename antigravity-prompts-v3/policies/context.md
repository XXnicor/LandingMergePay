# Policy — Context Engineering

## Objetivo

Maximizar sinal útil por token/contexto consumido.

## 1. Princípio

Use o menor conjunto de contexto que permita uma decisão correta.

Mais contexto não é automaticamente melhor.

## 2. Ordem de recuperação

```text
spec/tarefa ativa (specs/<task>/task.md)
→ memória semântica do projeto (MCP ai-memory: memory_query com workspace/project de .ai-memory.toml)
→ símbolos/arquivos diretos no repositório (código real sempre vence)
→ policy necessária
→ generated
→ docs locais
→ docs externas oficiais
```

## 3. Cut test

Antes de adicionar contexto, pergunte:

> Remover isso aumenta a chance de erro material?

Se não, não carregue por padrão.

## 4. Progressive disclosure

Referencie primeiro. Expanda somente quando necessário.

Prefira:

```text
path + símbolo + trecho relevante
```

a:

```text
arquivo inteiro + diretório inteiro + transcript
```

## 5. Context freshness

Se um fato muda com o repositório e estiver em `generated/`, regenere quando relevante.

Não trate snapshot stale como autoridade.

## 6. Compaction

Handoff/progress deve preservar:

- decisões;
- evidências;
- estado;
- next action.

Deve remover:

- conversa;
- tentativas sem consequência;
- logs longos;
- explicações recuperáveis.

## 7. Tools & Orçamento de Skills (Max 6–10 Skills)

Runtimes de agentes injetam o catálogo de todas as skills disponíveis no prompt inicial de toda sessão. Dezenas de skills inflam o contexto estático (*context rot*) e competem com o `routing.md`.

Regras obrigatórias para repositórios que usam este harness:
- **Orçamento estrito:** Mantenha entre **6 e 10 skills** ativas por projeto.
- ** Escopo permitido em `.agents/skills/`:**
  1. Contexto específico do domínio/produto (`<projeto>-context`);
  2. Operação/DevOps local do projeto (`<projeto>-devops`);
  3. Ferramentas de inspeção de runtime (ex.: `chrome-devtools-debugger`);
  4. Fronteiras críticas específicas da stack (ex.: migrations/RLS);
  5. Engenharia reversa pesada sob demanda (`architectural-analyzer`, `component-deep-analyzer`).
- **Proibido criar skills de persona ou metodologia genérica:** Não mantenha skills como `senior-frontend`, `scrum-master`, `code-review` genérico ou micro-wrappers de `tdd-*` — procedimentos gerais já vivem em `workflows/` sob *progressive disclosure*.
- **Fonte única:** `.agents/skills/` é o diretório canônico. Se outro runner exigir `.claude/skills` ou `.agent/skills`, aponte via symlink; nunca mantenha cópias físicas duplicadas (`scripts/prune-skills.py`).
- Use `generated/capabilities.md` como mapa de ferramentas e MCPs disponíveis.

## 8. Higiene de `specs/`, Arquivamento Contínuo & Memória (`ai-memory` MCP)

O gerenciamento de estado e conhecimento separa **Working Memory da Tarefa** de **Memória Semântica do Projeto**:

1. **Camada 1 — Working Memory (`specs/<task>/task.md`):**
   - `specs/` é área exclusiva de trabalho ativo (mantenha idealmente ≤ 10 tarefas abertas).
   - Contém critérios de aceite verificáveis, plano de execução, gates de risco e checkpoint da tarefa em andamento.
   - **Zero binários/dumps em `specs/`:** Nunca armazene PDFs, HTMLs renderizados, imagens ou payloads JSON/TXT `> 150KB` dentro de `specs/<task>/`. Salve insumos brutos em `docs/fixtures/` ou `test/fixtures/` e referencie apenas o caminho.

2. **Camada 2 — Memória Semântica & Episódica (`ai-memory` MCP, sem hooks de chat bruto):**
   - Operamos o `ai-memory` exclusivamente via ferramentas MCP explícitas (sem hooks de captura automática de prompts/outputs brutos e sem skills globais redundantes).
   - **Escopo Obrigatório (`.ai-memory.toml`):** Todo projeto possui um arquivo `.ai-memory.toml` na raiz declarando `workspace` e `project`. Clientes MCP estáticos devem passar `workspace` e `project` explicitamente em toda chamada a `memory_query`, `memory_read_page`, `memory_write_page`, `memory_patch_page` e `memory_briefing`.
   - **Estrutura de Páginas na Wiki (`OKF v0.2`):**
     - `decisions/<slug>.md` (`kind: "decision"`, `tier: "semantic"`, `pinned: true`): ADRs, trade-offs arquiteturais e decisões de negócio/integração que não devem sofrer *decay*.
     - `concepts/<dominio>.md` (`kind: "concept"` ou `"gotcha"`, `tier: "semantic"`): regras de subsistemas, invariantes de banco/RLS e armadilhas conhecidas (*gotchas*).
     - `decisions/spec-<task-id>.md`: síntese estruturada gerada automaticamente pelo `scripts/archive-task.py` ao arquivar uma spec concluída.

3. **Transição `COMPLETE` ➔ Consolidação ➔ Arquivo:**
   - Assim que uma tarefa atingir `COMPLETE` e for integrada:
     1. Promova decisões de domínio/arquitetura inéditas ou *gotchas* críticos para `ai-memory` via `memory_write_page` / `memory_patch_page`;
     2. Arquive a spec de `specs/` para `docs/archive/specs/` via `python3 scripts/archive-task.py --all-completed --apply` (que também indexa o resumo da spec no `ai-memory` automaticamente).

## 9. Busca de Código vs. External Context

- **No repositório:** Busca lexical determinística (`rg`, `glob`, árvore de arquivos e erros do typechecker/LSP) + leitura focal supera indexação vetorial/GraphRAG externa para código-fonte.
- **Documentação externa:**
  - prefira fonte oficial/primária;
  - registre versão/data quando comportamento for version-sensitive;
  - traga apenas contrato relevante;
  - não substitua evidência do repositório por tutorial genérico.

## 10. Anti-padrões

- context flooding e catálogos com 20+ skills genéricas;
- Graph/Loop engineering burocrático (grafos multi-agente fixos ou loops cegos sem supervisão);
- RAG vetorial sem pergunta ou para substituir leitura exata de símbolos;
- leitura recursiva por reflexo ou dumps pesados dentro de `specs/`;
- prompts com if/else enciclopédicos ou repetição de policy em workflow;
- usar transcript de chat como memória persistente.
