# Workflow — Planning

## Objetivo

Transformar spec + evidência em unidades executáveis, verificáveis e reversíveis.

Este arquivo define **como planejar**. O plano da tarefa fica em `specs/<task>/plan.md`.

## Autoridade

Read-only em produção. Pode criar/editar artefatos da tarefa.

## Pré-condição

Se houver incerteza que muda o plano, volte a discovery.

## Processo

### 1. Reafirme contrato

Resuma:

- outcome;
- acceptance criteria;
- non-goals;
- invariantes;
- risco.

Não reescreva toda a spec.

### 2. Determine menor superfície & Orçamento de Arquivos

Separe explicitamente os arquivos esperados em `MODIFY` vs. `CREATE` (marcando como `EXPECTED` até confirmados; não invente paths):

- Priorize `MODIFY` e simplificação de módulos existentes sobre `CREATE`.
- Proibido planejar arquivo novo, helper, hook ou wrapper para lógica de call-site único.
- Cada código de produção em `CREATE` (exceto testes e arquivos SQL aprovados em gate) deve justificar em uma linha por que não cabe em um arquivo existente de `MODIFY`.

### 3. Decomponha

Cada unidade deve produzir um estado verificável.

Formato:

```yaml
id: P1
objective:
depends_on: []
context:
changes:
  modify: []
  create: [] # exigir justificativa curta por arquivo criado
oracle:
invalidation:
rollback:
risk:
```

### 4. Oráculos

Prefira verificadores próximos da mudança:

1. teste focal;
2. type/static;
3. integração;
4. E2E;
5. smoke/manual quando apropriado.

Não use “ver se funciona” como único oracle.

### 5. Invalidation criteria

Cada unidade material deve dizer o que torna o plano inválido.

Exemplos:

- contrato real difere do esperado;
- schema ausente;
- API incompatível;
- nova dependency obrigatória;
- boundary de segurança diferente.

### 6. Rollback

Defina rollback proporcional.

Para uma criação de arquivo local: remoção pode bastar.

Para migration/dados: expand-contract/backfill/recovery precisa ser explícito.

### 7. Human gates

Marque onde julgamento humano é necessário.

Não distribua gates entre unidades LOW/MEDIUM sem decisão material.

- **Gate de Schema / DDL Declarativo Primeiro (`HIGH`):** Antes de gerar qualquer arquivo `.sql` de migration, pare em `NEEDS_DECISION` apresentando o rascunho mínimo declarativo (`CREATE`/`ALTER`, `INDEX`, `CHECK`, `UNIQUE`, `FK`). Lógica procedural (`PL/pgSQL`, `FUNCTION`/RPC, `TRIGGER`, `DO $$` ou backfill complexo) é proibida por padrão; se estritamente inevitável, justifique no gate por que DDL declarativo + transação na aplicação não bastam e registre no SQL aprovado `-- harness-allow: procedural-sql: <motivo>`.

## Definition of Ready

Plano está `READY` quando:

- acceptance criteria têm caminho de prova;
- dependências estão ordenadas;
- nenhuma premissa material permanece escondida;
- risco/gates estão classificados;
- rollback é compatível com risco.

## Saída

Atualize `specs/<task>/plan.md`.

Estado:

`READY | NEEDS_DECISION | INVALIDATED | BLOCKED`
