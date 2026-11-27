# Referências de Engenharia — base conceitual da v3

Este arquivo é documentação humana. Não precisa ser carregado pelo agente durante tarefas comuns.

## OpenAI — Harness engineering

https://openai.com/index/harness-engineering/

Princípios incorporados:

- `AGENTS.md` curto como mapa, não enciclopédia;
- repository knowledge estruturado;
- qualidade deslocada para scaffolding, feedback loops e control systems;
- enforcement contínuo de invariantes;
- foco em ambiente e ferramentas que permitam autonomia confiável.

## Anthropic — Effective context engineering for AI agents

https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents

Princípios incorporados:

- contexto é recurso finito;
- usar o menor conjunto de tokens de alto sinal;
- evitar prompts excessivamente hardcoded/brittle;
- progressive disclosure e just-in-time context;
- contexto engloba prompt, tools, histórico e dados externos.

## Anthropic — Effective harnesses for long-running agents

https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents

Princípios incorporados:

- progresso incremental;
- estado persistente entre context windows;
- Git + progress artifacts para retomada;
- não tentar “one-shot” tarefas longas;
- deixar ambiente limpo para a próxima sessão.

## OpenAI — Agent Improvement Loop

https://developers.openai.com/cookbook/examples/agents_sdk/agent_improvement_loop

Princípios incorporados:

- harness é instruções + tools + routing + output requirements + validation;
- traces e feedback viram evals;
- evals devem orientar mudanças no harness;
- melhoria deve ser baseada em evidência de execução.

## Anthropic — Demystifying evals for AI agents

https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents

Princípios incorporados:

- combinar graders code-based, model-based e human quando necessário;
- regression evals protegem capacidades existentes;
- medir tool use, outcome, static analysis e eficiência;
- baseline e regressão tornam mudanças comparáveis.

## GitHub Spec Kit — Specification-Driven Development

https://github.com/github/spec-kit
https://github.com/github/spec-kit/blob/main/spec-driven.md

Princípios incorporados:

- spec como artefato primário para mudanças não triviais;
- implementação deriva de intent/spec e plano;
- separar requisitos do mecanismo de implementação;
- não aplicar cerimônia spec-driven indiscriminadamente a mudanças triviais.

## Fabio Akita (`akitaonrails/ai-memory`) & Karpathy LLM Wiki

https://github.com/akitaonrails/ai-memory

Princípios incorporados (Opção 1 — MCP Semântico sem ruído de hooks brutos):

- separação entre Working Memory da tarefa ativa (`specs/<task>/task.md`) e Memória Semântica/Episódica de longo prazo (`ai-memory` OKF v0.2 Wiki + SQLite FTS5/embeddings locais);
- *compile-not-retrieve*: ao concluir e arquivar uma spec, promover decisões (`Decisions & Trade-offs`), invariantes e *gotchas* para páginas duráveis indexadas por domínio;
- escopo explícito por repositório via `.ai-memory.toml` (`workspace` + `project`).

## Nota

A v3 não tenta copiar um framework específico. Ela combina princípios públicos com as necessidades concretas de um repositório SaaS multi-tenant e com o uso de agentes de coding em IDE/CLI.
