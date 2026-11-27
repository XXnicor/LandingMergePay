# Workflow — Codebase Audit & Reverse Engineering

## Objetivo

Produzir compreensão arquitetural e extração de regras de negócio fundamentadas em código real, sem mutação da codebase e com consumo eficiente de contexto.

Utilize este workflow para onboarding em novos repositórios, preparação de grandes refatorações ou engenharia reversa de módulos críticos legados.

---

## Autoridade

**Read-only**. Este workflow não possui autoridade para modificar código de produção, schemas ou testes. Ele pode criar e atualizar artefatos de documentação e auditoria em `docs/architecture/audits/` ou `specs/<task>/`.

---

## Entrada

- Repositório completo ou módulo selecionado.
- Pergunta norteadora ou motivação da auditoria (ex: *"mapear arquitetura geral"*, *"entender regras do módulo financeiro"*, *"planejar refatoração do motor de busca"*).
- `00-operating-contract.md` e `policies/context.md`.

---

## Processo de Execução

```text
1. Definição do Escopo
       │
       ▼
2. Análise Macroscópica (architectural-analyzer)
       │
       ▼
3. Triagem de Componentes Críticos (Filtro Anti-Cerimônia)
       │
       ▼
4. Análise Microscópica Seletiva (component-deep-analyzer)
       │
       ▼
5. Consolidação de Riscos & Próximos Passos
```

### 1. Definição do Escopo e Perguntas Norteadoras

Antes de varrer arquivos, determine:
- O objetivo é **Geral (Todo o sistema)** ou **Focal (Um domínio específico)**?
- Quais incertezas precisam ser respondidas?
- O resultado subsidiará um plano ativo em `specs/<task>/` ou ficará como documentação permanente em `docs/`?

### 2. Análise Macroscópica (Macro-Discovery)

Ative o especialista [`skills/architectural-analyzer/SKILL.md`](../skills/architectural-analyzer/SKILL.md):
- Identifique a stack real, pontos de entrada, boundaries e acoplamento entre camadas.
- Salve o relatório em `docs/architecture/audits/arquitetura-geral.md` (ou `specs/<task>/discovery-arquitetural.md`).

### 3. Triagem de Componentes Críticos (Filtro Anti-Cerimônia)

**Atenção:** Nunca rode análise profunda em todos os arquivos por reflexo. Isso viola a política de *Context Engineering* do harness.

A partir do relatório macroscópico, selecione no máximo 2 a 5 componentes que apresentem:
- Alto acoplamento eferente ou aferente ($Ca$ ou $Ce$ elevados).
- Lógica de negócio opaca ou contratos externos não documentados.
- Risco de regressão para a tarefa em vista.

### 4. Análise Microscópica Seletiva (Deep Dive)

Para cada componente crítico selecionado, ative o especialista [`skills/component-deep-analyzer/SKILL.md`](../skills/component-deep-analyzer/SKILL.md):
- Extraia regras de negócio reais, fluxos de dados, endpoints e validações.
- Salve os relatórios individualizados em `docs/architecture/audits/componentes/<nome>.md`.

### 5. Consolidação & Conclusão

Sintetize os achados materiais:
- Liste os riscos arquiteturais observados (`OBSERVED`).
- Aponte os gaps de teste e fragilidades de transação.
- Indique se a próxima fase é `planning` (para planejar uma alteração) ou encerramento da sessão.

---

## Saída do Workflow

```text
STATE: COMPLETE | NEEDS_DECISION | BLOCKED
AUDIT_SCOPE: GLOBAL | COMPONENT
MACRO_REPORT: docs/architecture/audits/arquitetura-geral.md
COMPONENTS_ANALYZED:
- Componente 1: docs/architecture/audits/componentes/comp-1.md
CRITICAL_RISKS_FOUND:
- R1: ...
NEXT_RECOMMENDED_WORKFLOW: planning | architecture | none
```

---

## Anti-padrões

- **Varredura exaustiva cega:** Aplicar deep analysis em dezenas de utilitários triviais.
- **Relatórios sem linha de código:** Afirmar que existe uma regra sem apontar `arquivo.ts:linha`.
- **Confundir intenção com fato:** Documentar uma regra que não existe no código apenas porque está descrita em um comentário desatualizado.
- **Edição oportunista:** Tentar corrigir um bug ou formatar código durante a fase de auditoria.
