# USAGE — Manual Humano de Operação do Harness v3

Este arquivo é para o desenvolvedor. Ele explica como usar o harness no dia a dia.

**Não inclua `USAGE.md` no contexto padrão do agente.** Os workflows operacionais já possuem as instruções necessárias. Use este manual quando você quiser entender o sistema, treinar alguém, depurar o próprio workflow ou lembrar um padrão de invocação.

---

## 1. Modelo mental

Você não deve tratar a v3 como uma coleção de prompts que precisa selecionar e colar manualmente.

O modelo diário é:

```text
VOCÊ
  │
  │ descreve problema + requisitos
  ▼
AGENTS.md
  │
  ▼
session-start
  │
  ▼
routing.md
  │
  ├── pequena mudança ──► implementation
  ├── feature ──────────► discovery/planning/implementation
  ├── bug ──────────────► bugfix
  ├── arquitetura ──────► architecture + human gate
  └── review ───────────► review
```

Sua responsabilidade é transmitir a intenção e tomar decisões humanas materiais. O harness cuida do procedimento técnico.

---

## 2. O que você faz vs. o que o agente faz

| Responsabilidade | Você | Agente/Harness |
|---|:---:|:---:|
| Descrever problema e resultado esperado | ✅ | |
| Informar restrições de produto/negócio | ✅ | |
| Explicitar fora de escopo quando importante | ✅ | |
| Escolher workflow manualmente | | ✅ |
| Classificar risco inicial | | ✅ |
| Descobrir arquivos afetados | | ✅ |
| Criar plano quando necessário | | ✅ |
| Implementar | | ✅ |
| Executar verificações | | ✅ |
| Diagnosticar falha de teste | | ✅ |
| Aprovar mudança irreversível/material | ✅ | |
| Decidir trade-off de produto/arquitetura | ✅ | |
| Aceitar risco residual relevante | ✅ | |

---

## 3. Prompt mínimo recomendado

Na maioria das tarefas:

```text
[Descreva o que precisa mudar.]

Requisitos:
- ...
- ...

Fora de escopo:
- ...

Use o harness v3 deste repositório.
```

Não diga “use discovery, depois planning, depois implementation” salvo quando você estiver deliberadamente depurando o harness. O routing deve tomar essa decisão.

---

# PARTE I — TAREFAS DO DIA A DIA

## 4. Mudança pequena e reversível

### Exemplo

```text
Na tela de edição de contrato, altere o label
"Salvar contrato" para "Salvar alterações".

Use o harness v3.
```

### Fluxo esperado

```text
session-start
→ implementation
→ verification
```

O agente deve:

1. conferir o workspace;
2. localizar o componente;
3. montar mini-plano inline;
4. fazer diff mínimo;
5. executar verificação proporcional;
6. inspecionar diff;
7. concluir.

### O que NÃO deve acontecer

- criar quatro documentos em `specs/`;
- fazer discovery de sete camadas;
- consultar documentação externa;
- rodar todo o E2E sem motivo;
- pedir aprovação humana para editar um label.

---

## 5. Feature pequena, mas multi-arquivo

### Exemplo

```text
Adicione filtro por status à listagem de contratos.

Requisitos:
- active, expired e cancelled;
- sem filtro, manter comportamento atual;
- persistir filtro na URL;
- não alterar schema nem API pública.

Use o harness v3.
```

Se a superfície estiver clara, o fluxo pode ser:

```text
session-start
→ planning
→ implementation
→ review
```

Se a codebase ainda não revelar claramente onde filtro/URL/query são tratados:

```text
session-start
→ discovery
→ planning
→ implementation
→ review
```

Uma feature multi-arquivo não é automaticamente HIGH risk. O risco depende de comportamento, reversibilidade e boundaries.

---

## 6. Feature grande / trabalho de múltiplas sessões

### Exemplo

```text
Implemente distrato automatizado de contratos.

Resultado:
- calcular multa proporcional;
- gerar documento;
- persistir estado do distrato;
- integrar com assinatura existente;
- manter isolamento multi-tenant.

Fora de escopo:
- renegociação de dívida;
- novo gateway;
- mudança no modelo de cobrança.

Use o harness v3.
```

### Fluxo esperado

```text
session-start
→ discovery
→ planning
→ implementation incremental
→ review
→ documentation
```

### Artefatos

Você pode criar os artefatos manualmente ou usar:

```bash
python3 antigravity-prompts-v3/scripts/new-task.py contract-termination \
  --title "Distrato automatizado"
```

Depois preencha a spec antes de implementação.

Crie:

```text
specs/contract-termination/
├── spec.md
├── plan.md
├── progress.md
└── decisions.md
```

### Papéis

`spec.md`
: define intenção, comportamento, critérios de aceite, restrições e non-goals.

`plan.md`
: define unidades de execução, dependências, arquivos/símbolos, oráculos, rollback e invalidação.

`progress.md`
: registra estado transitório, evidências e próximo passo.

`decisions.md`
: registra decisões que precisam sobreviver à sessão.

---

## 7. Como escrever uma boa tarefa/spec

Uma boa tarefa responde:

1. **Qual comportamento precisa existir?**
2. **Como saberemos que está correto?**
3. **Que limites são importantes?**
4. **O que explicitamente não faz parte?**

Evite transformar a tarefa em um plano técnico prematuro.

Ruim:

```text
Crie src/lib/foo.ts, depois route X e hook Y usando pattern Z.
```

Melhor:

```text
Usuários precisam filtrar contratos por status.
O filtro deve sobreviver a refresh via URL e não deve alterar
o comportamento quando nenhum status for informado.
```

Deixe o agente descobrir a implementação real na codebase.

---

# PARTE II — BUGS

## 8. Bug reproduzível

### Prompt

```text
Bug:
ao clicar duas vezes rapidamente em "Confirmar pagamento",
dois repasses podem ser criados.

Esperado:
uma operação financeira deve ser idempotente.

Observado:
dois registros aparecem.

Investigue a causa raiz, corrija e valide usando o harness v3.
```

### Fluxo

```text
session-start
→ bugfix
→ review
```

O bugfix deve mapear:

```text
trigger
→ mecanismo causal
→ propagação
→ sintoma
```

Depois obter a evidência mais forte viável, corrigir a causa e verificar não regressão.

Planning só entra se a causa revelar uma mudança estrutural.

---

## 9. Bug intermitente / ambiente

Exemplo:

```text
Depois de algumas horas o worker perde conexão com Redis
e alguns jobs deixam de processar.

O problema é intermitente.
Investigue e corrija usando o harness v3.
```

Aqui não é obrigatório inventar um teste RED determinístico imediatamente.

Use a evidence ladder:

1. teste automatizado reproduzível;
2. fixture/reprodução controlada;
3. integração local controlada;
4. trace/log/stack/request-response;
5. evidência manual reproduzível;
6. hipótese instrumentada ainda pendente.

A força da conclusão nunca pode ultrapassar a força da evidência.

---

## 10. Incidente urgente

Quando produção está sendo afetada:

```text
Incidente:
[impacto]

Prioridade:
mitigar impacto com a menor mudança reversível possível.

Não aplique mudança destrutiva sem human gate.
Depois da mitigação, investigue causa raiz e deixe regression coverage.
```

O harness deve diferenciar:

```text
mitigation
≠
root-cause fix
```

Nunca marque `COMPLETE` apenas porque o impacto cessou se a tarefa também exigir causa raiz.

---

# PARTE III — RISCO E AUTONOMIA

## 11. LOW

Exemplos:

- copy;
- CSS local;
- ajuste de componente isolado;
- validação local sem contrato público;
- pequena correção reversível.

Comportamento esperado:

```text
AUTO
```

Sem aprovação intermediária.

---

## 12. MEDIUM

Exemplos:

- feature multi-arquivo;
- regra de negócio reversível;
- novo endpoint interno compatível;
- integração em módulo existente sem mudança estrutural.

Comportamento:

```text
GUARDED
```

O agente pode avançar quando os oráculos passam e as premissas continuam válidas.

---

## 13. HIGH

Exemplos:

- schema/migration;
- RLS/auth;
- contrato público;
- pagamentos;
- nova integração estrutural;
- infraestrutura;
- grande blast radius.

Fluxo contém human gate antes da primeira decisão/mutação material que não seja trivialmente reversível.

---

## 14. CRITICAL

Exemplos:

- exclusão/destruição de dados;
- credenciais/segredos;
- mutação crítica em produção;
- dinheiro irreversível;
- incidente de segurança;
- rollback incerto.

O agente pode investigar e preparar plano/evidência, mas não executar mutação crítica sem autorização explícita.

---

## 15. O que é um human gate bom

Bom:

```text
NEEDS_DECISION

Decisão:
a correção exige alterar a policy RLS de contracts.

Evidência:
[...]

Opção A:
[...]

Opção B:
[...]

Riscos:
[...]

Recomendação:
[...]

Próximo passo se aprovado:
[...]
```

Ruim:

```text
Posso continuar?
```

Human gate existe para julgamento, não para autorização de operações normais.

---

# PARTE IV — CONTINUIDADE

## 16. Encerrando uma sessão incompleta

Se a tarefa não terminou, o agente deve atualizar `progress.md` com:

- estado;
- fase;
- unidade ativa;
- fatos verificados;
- verificações executadas;
- arquivos modificados;
- bloqueios;
- próximo passo concreto.

Use:

```text
Prepare o handoff desta tarefa usando o harness v3.
```

Ou simplesmente encerre uma tarefa longa pedindo:

```text
Atualize o estado persistido da tarefa antes de encerrar.
```

---

## 17. Continuando amanhã

Prompt:

```text
Continue a tarefa `contract-termination`
a partir do estado persistido no harness v3.
```

A ordem ideal é:

```text
spec.md
→ progress.md
→ git status/log
→ plan.md somente para unidade ativa/dependências
→ arquivos da unidade
```

O agente não deve redescobrir o projeto inteiro.

---

## 18. Alternando de modelo/agente

Use o mesmo mecanismo.

Antes da troca:

```text
Atualize progress.md com evidências, estado do Git e próximo passo.
```

No novo agente:

```text
Retome `<task-id>` usando o estado persistido.
Não reabra contexto já comprovado salvo se houver divergência.
```

---

# PARTE V — REVIEW

## 19. Review adversarial

Prompt:

```text
Faça review adversarial das alterações atuais usando o harness v3.
```

O review deve começar pelo diff e selecionar eixos conforme a superfície.

Exemplo: mudança só de UI não justifica auditoria profunda de Vault/BullMQ.

Mudança em pagamentos/RLS/webhooks deve carregar policies relevantes e tentar falsificar:

- isolamento;
- autorização;
- idempotência;
- concorrência;
- segredos;
- erro/retry;
- testes;
- compatibilidade.

Veredictos:

```text
APPROVE
REQUEST_CHANGES
INSUFFICIENT_EVIDENCE
```

---

## 20. Review antes de commit/PR

Prompt útil:

```text
Revise o diff atual como se fosse um PR.
Priorize bugs, segurança, quebra de contrato e testes faltantes.
Não altere código.
Use o harness v3.
```

---

# PARTE VI — ARQUITETURA

## 21. Decisão arquitetural

Prompt:

```text
Precisamos decidir como implementar [problema].

Analise alternativas, trade-offs, reversibilidade, risco operacional,
compatibilidade e impacto no modelo atual.

Não implemente mudança material antes do human gate.
Use o harness v3.
```

Fluxo:

```text
session-start
→ discovery
→ architecture
→ planning
→ HUMAN_GATE
→ implementation
```

Architecture não deve virar desculpa para over-engineering. Compare alternativas contra drivers reais e prefira a solução mais simples que satisfaça os requisitos.

---

# PARTE VII — DOCUMENTAÇÃO

## 22. Atualização documental

Depois de feature relevante:

```text
Sincronize a documentação canônica afetada pela mudança atual.
Não documente comportamento não comprovado.
Use o harness v3.
```

A documentação deve apontar para fontes canônicas e evitar espelhar centenas de linhas de código.

---

# PARTE VIII — APRENDIZADO

## 23. Usando o projeto para estudar

Prompt:

```text
Quero entender como o isolamento multi-tenant funciona
neste projeto.

Use a skill de learning do harness v3.
Modo: CODE_WALKTHROUGH.
```

Ou:

```text
Explique o fluxo de formalização usando código real do projeto.
Não implemente nada.
Use learning/CODE_WALKTHROUGH.
```

Learning é opt-in e não deve ser misturado com implementação autônoma.

---

# PARTE IX — CONTEXTO

## 24. Quando consultar documentação externa

Prioridade:

```text
código/config/schema local
→ docs locais canônicos
→ documentação oficial externa
→ fontes secundárias somente se necessário
```

Use documentação externa quando o repositório não puder responder uma questão de API/comportamento atual.

Não faça web search genérico por reflexo.

---

## 25. Quando regenerar `generated/`

Rode:

```bash
python3 antigravity-prompts-v3/scripts/generate-context.py
```

quando:

- dependências mudarem;
- scripts mudarem;
- migrations/schema mudarem;
- ferramentas/capabilities mudarem;
- houver suspeita de snapshot stale.

Os arquivos `generated/` são conveniência, não autoridade maior que o repositório.

---

# PARTE X — MANUTENÇÃO DO HARNESS

## 26. Quando rodar harness lint

Após alterar arquivos do harness:

```bash
python3 antigravity-prompts-v3/scripts/harness-lint.py
```

Ele procura problemas estruturais como:

- caminhos absolutos;
- referências inválidas;
- estados obsoletos;
- duplicações proibidas;
- estrutura ausente.

---

## 27. Quando rodar verify

Após uma mudança relevante no harness:

```bash
bash antigravity-prompts-v3/scripts/verify-harness.sh
```

---

## 28. Evals

Toda vez que você encontrar uma falha recorrente do agente, pergunte:

> Isso é um caso de eval?

Exemplos:

- agente cria plano gigante para mudança trivial;
- ignora human gate em migration;
- declara COMPLETE sem testes;
- altera arquivo fora do escopo;
- reabre contexto desnecessário;
- corrige sintoma sem causa;
- review esquece tenant isolation.

Capture a execução em `run.json` e pontue contra um caso.

```bash
python3 antigravity-prompts-v3/scripts/score-run.py \
  antigravity-prompts-v3/evals/cases/001-low-risk-routing.json \
  run.json
```

---

# PARTE XI — ANTI-PADRÕES DE USO HUMANO

## 29. Não micromanage o agente

Evite:

```text
Abra X.
Leia Y.
Depois pense.
Depois me pergunte.
Depois edite Z.
```

a menos que essas etapas façam parte da decisão que você precisa impor.

Dê intenção, critérios e limites. O harness deve descobrir o procedimento.

---

## 30. Não transforme tudo em spec persistente

Se custa mais documentar que executar e verificar, não crie cerimônia.

Use spec persistente quando houver:

- dependências;
- várias sessões;
- risco;
- múltiplos subsistemas;
- decisão de arquitetura;
- rollback importante;
- contrato que precisa sobreviver ao chat.

---

## 31. Não confunda documentação longa com contexto bom

Um workflow curto não significa pouco rigor.

Rigor vem de:

```text
invariantes
+ estado
+ ferramentas
+ código real
+ oráculos
+ gates
+ feedback
```

não de repetir a stack em cada prompt.

---

# PARTE XII — RECEITAS RÁPIDAS

## 32. Feature

```text
Implemente [feature].

Resultado esperado:
- ...

Critérios:
- ...

Fora de escopo:
- ...

Use o harness v3.
```

## 33. Bug

```text
Bug:
[...]

Esperado:
[...]

Observado:
[...]

Investigue causa raiz, corrija e valide.
Use o harness v3.
```

## 34. Review

```text
Faça review adversarial do diff atual usando o harness v3.
```

## 35. Arquitetura

```text
Analise a decisão [X] e produza alternativas com trade-offs.
Não implemente antes de eventual human gate.
Use o harness v3.
```

## 36. Continuar tarefa

```text
Continue `<task-id>` usando spec/progress persistidos.
Use o harness v3.
```

## 37. Learning

```text
Explique [assunto] com grounding na codebase.
Modo CODE_WALKTHROUGH.
Use a skill learning do harness v3.
```

---

## 38. Sinal de que o harness está funcionando

Você deveria observar:

- prompts humanos menores;
- menos leitura redundante;
- menos perguntas “posso continuar?”;
- menor scope creep;
- mais evidência antes de concluir;
- retomada rápida em nova sessão;
- planos persistentes somente quando justificáveis;
- decisões críticas escaladas com contexto suficiente;
- erros recorrentes virando evals/guardrails.

Se isso não acontecer, não adicione mais prosa automaticamente. Capture a falha, descubra em que camada ela nasceu — routing, policy, workflow, tool, verifier, state ou model behavior — e corrija a camada certa.

---

# PARTE XIII — MEMÓRIA SEMÂNTICA DE LONGO PRAZO (`ai-memory` MCP)

## 39. Como funciona a separação `specs/` (Working Memory) vs. `ai-memory` (Semantic Wiki)

Para evitar que dezenas de pastas em `specs/` acumulem indefinidamente ou virem um "arquivo morto" inacessível em `docs/archive/specs/`, o Harness v3 adota a **Opção 1 (Integração via Servidor MCP `ai-memory`, sem hooks de chat bruto)**:

1. **Durante a tarefa ativa (`Working Memory`):**
   - A tarefa em andamento vive em `specs/<task-id>/task.md` com seus critérios de aceite, plano, gates de risco e evidências.
2. **Antes de investigar um módulo (`session-start` / `discovery`):**
   - O agente consulta `memory_query` (passando `workspace` e `project` definidos no `.ai-memory.toml` da raiz do repositório) para recuperar decisões arquiteturais, invariantes de banco/RLS e *gotchas* já descobertos em tarefas passadas.
3. **Na conclusão (`COMPLETE` ➔ `ai-memory` ➔ Archive):**
   - O agente grava decisões de domínio/ADRs duráveis em `decisions/<slug>.md` (`pinned: true`) ou armadilhas técnicas em `concepts/<dominio>.md` via `memory_write_page` / `memory_patch_page`.
   - O script `archive-task.py` extrai automaticamente as seções de alto sinal da spec (`Intent`, `Acceptance Criteria`, `Constraints`, `Decisions & Trade-offs`, `Fatos Observados`), grava `decisions/spec-<task-id>.md` no `ai-memory` e move a pasta concluída para `docs/archive/specs/`.

### Comandos úteis no dia a dia

```bash
# Verificar status do servidor ai-memory (systemd --user na porta 49374)
ai-memory status

# Arquivar todas as specs COMPLETE do projeto atual e sincronizá-las no ai-memory
python3 antigravity-prompts-v3/scripts/archive-task.py --all-completed --apply

# Indexar todas as specs históricas (ativas e já arquivadas) de um projeto no ai-memory
python3 antigravity-prompts-v3/scripts/archive-task.py --backfill-memory --apply

# Pesquisar na memória semântica do projeto via terminal (FTS5)
ai-memory search "clicksign"
ai-memory recent

# Ler uma página específica da Wiki do projeto
ai-memory read-page --path decisions/spec-kan-655-impedir-exclusao-destrutiva-lead-formalizacao.md
```

- **Web UI Local:** `http://127.0.0.1:49374/web` (usuário: qualquer nome; senha: conteúdo do arquivo de token em `~/.local/share/ai-memory/auth-tokens/default`).
