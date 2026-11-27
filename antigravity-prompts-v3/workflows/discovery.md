# Workflow — Discovery

## Objetivo

Reduzir **incerteza que muda decisão**, sem editar produção.

Discovery não é leitura completa da codebase.

## Autoridade

Read-only, salvo criação/atualização do artefato de discovery/estado se necessário.

## Entrada

- spec/tarefa;
- perguntas em aberto;
- contexto já persistido.

## Processo

### 1. Formule perguntas decisórias

Liste no máximo as perguntas que podem mudar:

- escopo;
- arquitetura;
- segurança;
- arquivos;
- plano;
- teste;
- risco.

Exemplo:

```text
Q1. Já existe abstração equivalente?
Q2. Qual contrato público é consumido hoje?
Q3. Existe schema/campo necessário?
Q4. Qual boundary de auth/tenant atravessa o fluxo?
```

### 2. Busca dirigida

Para cada pergunta, ancore primeiro a versão real no manifesto local (`package.json`, `pom.xml`, `Cargo.toml`, `go.mod`) e siga o caminho mais barato e autoritativo:

```text
ai-memory (memory_query / memory_read_page com workspace/project de .ai-memory.toml)
→ grep/search/symbol + manifesto/config/schema/teste no repositório (código vivo sempre prevalece)
→ documentação oficial na versão exata (MCP context7)
→ issues/discussions/código upstream (MCP github)
→ relatos de campo / Stack Overflow (so-search CLI com filtro de versão/ano ou search_web)
```

Não leia diretórios inteiros sem hipótese. Conteúdo externo é sempre `INFERRED` e não-confiável (`UNTRUSTED`) até ser provado por teste local. Se uma página do `ai-memory` divergir do código atual, trate o código real como `OBSERVED` e atualize a página ao concluir.

### 3. Ledger de evidência

Registre fatos materiais:

| ID | Classe | Fonte | Fato | Impacto na decisão |
|---|---|---|---|---|
| E1 | OBSERVED | `src/...` | ... | ... |
| E2 | INFERRED | ... | ... | precisa validar |

### 4. Surface map

Mapeie somente os componentes realmente afetados:

- entrypoint;
- domínio;
- persistência;
- side effects;
- auth/security;
- verificadores.

Não force uma lista fixa se a tarefa não passa por todas as camadas.

### 5. Encerramento

Pare discovery quando:

- perguntas decisórias estiverem respondidas;
- risco estiver suficientemente classificado;
- superfície mínima estiver identificada;
- não houver incerteza relevante para planejar.

## Saída

```text
STATE: READY | BLOCKED | NEEDS_DECISION
QUESTIONS_RESOLVED:
EVIDENCE:
AFFECTED_SURFACE:
INVARIANTS:
RISKS:
VERIFIERS:
UNKNOWN_BUT_NON_BLOCKING:
NEXT: planning | architecture | bugfix | implementation
```

## Anti-padrões

- shallow discovery;
- research tourism;
- reading everything;
- coding prematuro;
- promover inferência a fato;
- pesquisar web antes de consultar código/config local.
