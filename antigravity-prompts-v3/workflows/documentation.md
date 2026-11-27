# Workflow — Documentation

## Objetivo

Sincronizar documentação canônica com comportamento **já comprovado**.

## Entrada

- diff/feature verificada;
- destinos documentais canônicos;
- evidência.

## Processo

### 1. Descubra destino canônico

Antes de criar arquivo novo, procure se já existe:

- README;
- setup;
- arquitetura;
- ADR;
- API docs;
- runbook;
- domínio;
- env/example;
- generated snapshot.

### 2. Documente fato, não intenção

Não escreva uma feature futura como existente.

Diferencie quando necessário:

- current behavior;
- planned;
- deprecated.

### 3. Evite code mirroring

Documente:

- contrato;
- responsabilidade;
- invariantes;
- exemplos pequenos;
- links/paths.

Não copie centenas de linhas que ficarão stale.

### 4. Verifique

Cheque:

- paths;
- links;
- nomes;
- comandos;
- config/env;
- compatibilidade com codebase.

Não rode build global só para atualizar texto, salvo se a documentação alterada gerar/compilar algo.

## Saída

```text
STATE: COMPLETE | BLOCKED
UPDATED:
SOURCE_EVIDENCE:
VALIDATION:
STALE_RISK:
```
