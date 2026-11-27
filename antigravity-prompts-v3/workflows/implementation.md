# Workflow — Implementation

## Objetivo

Aplicar a menor mudança segura que satisfaça a unidade ativa e produzir evidência verificável.

## Entrada

- tarefa/spec;
- unidade do plano ou mini-plano inline;
- policies relevantes;
- estado do workspace.

## Processo

### 1. Preflight

```bash
git status --short
git diff --stat
```

Se o workspace/plano divergir materialmente, `INVALIDATED`.

### 2. Contexto da unidade

Carregue:

- arquivos que serão modificados;
- interfaces/tipos chamados;
- teste/oracle;
- policy relevante.

Não recarregue todo o contexto da feature se a unidade é autocontida.

### 3. Mudança mínima & Orçamento Anti-Bloat

Em tarefas `LOW` (sem `plan.md`), explicite `[MODIFY]` vs. `[CREATE]` diretamente nos bullets do mini-plano inline.

Regras:

- respeite o orçamento `MODIFY`/`CREATE`: não crie arquivo fora do planejado nem extraia helper, hook ou wrapper para um único call-site (*inline-first*);
- em banco de dados (após `HUMAN_GATE`), mantenha DDL declarativo enxuto — sem `PL/pgSQL`, `TRIGGER` ou RPC não aprovados;
- sem refactor oportunista fora da superfície tocada;
- reutilize patterns existentes quando adequados;
- não adicione dependency sem necessidade;
- preserve contracts fora do escopo;
- trate warnings/erros que sua mudança introduzir;
- não esconda erro com casts/supressões/catch vazio.

### 4. Verificação incremental

Execute o oracle focal assim que a unidade estiver implementada.

Se falhar:

- capture erro;
- diagnostique;
- corrija dentro do escopo;
- não avance com base em “provavelmente está certo”.

### 5. Poda Pós-Verde (Refactor-to-Delete)

Com o oracle focal verde — e **antes** de declarar `COMPLETE` ou abrir review — faça uma passada exclusivamente subtrativa sobre `git diff`:

- remova código morto, imports/variáveis órfãs, estados derivados redundantes, fallbacks/guards impossíveis pelos tipos/schema e abstrações de uso único introduzidas na sessão;
- preserve estritamente o comportamento observável e **nunca** enfraqueça asserções de teste (`00-operating-contract.md` §10);
- se qualquer linha for podada, re-execute imediatamente o oracle focal e typecheck antes de avançar.

### 6. Atualize estado

Para tarefa persistente:

- marque unidade concluída somente com evidência;
- registre verificação;
- atualize próximo passo em `progress.md`.

### 7. Integração

Ao concluir todas as unidades, aplique `policies/verification.md`.

## Saída

```text
STATE: IN_PROGRESS | COMPLETE | BLOCKED | NEEDS_DECISION | INVALIDATED
UNIT:
CHANGED:
EVIDENCE:
DIFF_SCOPE:
RESIDUAL_RISK:
NEXT:
```

## Anti-padrões

- shotgun editing;
- tests-last sem motivo;
- false green;
- cleanup incidental;
- abstração/arquivo de uso único ou entrega sem poda pós-verde;
- ampliar escopo para “melhorar arquitetura”;
- usar human gate para ações normais.
