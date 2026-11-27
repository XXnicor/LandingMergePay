# Workflow — Architecture

## Objetivo

Tomar decisão técnica de alto impacto com drivers explícitos, alternativas reais, reversibilidade e gatilhos de revisão.

## Autoridade

Read-only em produção. Pode registrar decisão/ADR em artefato apropriado.

## Pré-condição

Discovery deve ter evidência suficiente sobre estado atual e constraints.

## Processo

### 1. Drivers

Liste somente drivers que realmente discriminam alternativas:

- segurança;
- custo operacional;
- simplicidade;
- performance;
- disponibilidade;
- consistência;
- compatibilidade;
- reversibilidade;
- time-to-deliver;
- observabilidade;
- manutenção.

### 2. Constraints

Diferencie:

- `HARD`: não pode violar;
- `SOFT`: preferência;
- `ASSUMPTION`: precisa ser testável.

### 3. Alternativas

Inclua:

- manter estado atual, quando plausível;
- opção mais simples;
- opções estruturalmente diferentes relevantes.

Não invente três alternativas cosméticas.

### 4. Trade-offs

Para cada opção:

- mecanismo;
- vantagens;
- custos;
- failure modes;
- impacto operacional;
- migration;
- rollback;
- quando escolher.

### 5. Recomendação

A recomendação deve apontar para drivers, não preferência estética.

Inclua:

- decisão;
- por quê;
- o que estamos aceitando perder;
- sinais que fariam reconsiderar.

### 6. Gate

Mudança HIGH/CRITICAL retorna `NEEDS_DECISION` antes de implementação material.

## Saída sugerida

Registre em `specs/<task>/decisions.md` (ou Seção 5 do `task.md`) e, uma vez aceita (`ACCEPTED`), promova para a memória semântica durável do projeto via `memory_write_page` em `decisions/<short-slug>.md` (`kind: "decision"`, `tier: "semantic"`, `pinned: true`, informando `workspace` e `project` de `.ai-memory.toml`):

```text
Decision:
Status: PROPOSED | ACCEPTED | REJECTED | SUPERSEDED
Context:
Drivers:
Constraints:
Alternatives:
Trade-offs:
Recommendation:
Rollback/Migration:
Revisit triggers:
Evidence:
```

## Anti-padrões

- microservice fetish;
- ferramenta nova sem driver;
- benchmark imaginário;
- irreversibilidade ignorada;
- matriz de notas falsa sem base;
- “best practice” sem contexto.