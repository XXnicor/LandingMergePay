# Migração — v2 → v3

## Objetivo

Migrar sem perder o rigor da v2 e sem carregar sua duplicação no novo harness.

## O que preservar

Preserve como ideias:

- evidence over confidence;
- distinção observado/inferido/desconhecido;
- workspace preflight;
- stop gates;
- minimal safe diff;
- review adversarial;
- causal debugging;
- handoff/continuidade;
- segurança multi-tenant e boundaries do projeto.

## O que NÃO copiar literalmente

Não copie para vários arquivos:

- detalhes da stack;
- versões;
- contagem de tabelas/migrations/testes;
- regras de RLS/Vault repetidas;
- checklists completos de todos os domínios;
- paths absolutos da máquina;
- exemplos muito específicos como regras universais.

## Mapeamento

| v2 | v3 |
|---|---|
| README de prompts | README + USAGE |
| contrato comum | `00-operating-contract.md` |
| session-start | `workflows/session-start.md` |
| discovery | `workflows/discovery.md` |
| planning protocolo | `workflows/planning.md` |
| plano da feature | `specs/<task>/plan.md` |
| implementation | `workflows/implementation.md` |
| bugfix | `workflows/bugfix.md` |
| review | `workflows/review.md` |
| architecture | `workflows/architecture.md` |
| documentation | `workflows/documentation.md` |
| handoff datado | `progress.md` + workflow handoff |
| learning | `skills/learning/SKILL.md` |
| tech-stack estático | policies + `generated/` |

## Passos

1. Instale `antigravity-prompts-v3/` paralelamente à v2.
2. Adicione entrypoint no `AGENTS.md`/`GEMINI.md` raiz.
3. Rode `generate-context.py`.
4. Rode `verify-harness.sh`.
5. Escolha 3–5 tarefas históricas reais e execute como eval.
6. Compare v2 e v3 em:
   - sucesso;
   - tokens/contexto;
   - comandos;
   - scope creep;
   - human gates;
   - false completion.
7. Só então remova a v2.

## Critério de migração concluída

A v3 deve demonstrar, em tarefas reais:

- mesma ou maior correção;
- menor contexto desnecessário;
- menos conflitos de instrução;
- retomada confiável;
- gates proporcionais;
- nenhuma perda de invariantes críticos.
