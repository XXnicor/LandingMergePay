# Workflow — Handoff & Context Checkpoint

## Objetivo

Preservar o estado mínimo acionável em disco para permitir recuperação imediata por uma nova sessão ou agente sem transportar ruído de conversa.

## 1. Gatilhos de Checkpoint (`CONTEXT_CHECKPOINT`)

Crie ou atualize o checkpoint em `specs/<task>/task.md` (ou `progress.md` se multi-file) quando:
1. **Transição de Fase:** Conclusão de discovery, planning ou implementation;
2. **Poluição / Degradação de Contexto:** A conversa acumula muitas mensagens ou outputs longos;
3. **Falhas Repetidas:** Duas ou mais tentativas consecutivas de solução foram descartadas;
4. **Interrupção:** Pausa da sessão, fim do dia ou troca de modelo/agente.

---

## 2. Conteúdo Obrigatório do Checkpoint

### O Que Persistir (Alto Sinal)
- **Estado Atual:** `READY | IN_PROGRESS | BLOCKED | NEEDS_DECISION | COMPLETE`;
- **Fase e Unidade Ativa:** ex.: `Implementation - Unidade 2`;
- **Workspace Git:** branch, commit HEAD e `git status --short`;
- **Fatos Comprovados (`OBSERVED`):** Comandos executados, exit code e escopo demonstrado;
- **Arquivos Modificados:** Lista exata de arquivos tocados e justificativa;
- **Decisões Tomadas:** Trade-offs consolidados na sessão;
- **Abordagens Descartadas:** O que foi tentado e falhou, para evitar que a próxima sessão repita o mesmo erro;
- **Próxima Ação Concreta Única:** Comando ou edição imediatamente seguinte (ex.: *"Executar pytest tests/test_billing.py e corrigir import em service.py"*).

### O Que NUNCA Persistir (Ruído)
- Outputs brutos gigantescos de comandos ou linters;
- Histórico de conversa ou mensagens de chat;
- Raciocínio interno ou chain-of-thought;
- Logs temporários facilmente reproduzíveis.

---

## 3. Retomada de Sessão

Ao iniciar uma nova sessão sobre uma tarefa existente:
1. Leia a seção de checkpoint em `specs/<task>/task.md`;
2. Execute `git status --short` e `git diff --stat`;
3. Valide se os arquivos em disco coincidem com o checkpoint (código e Git sempre vencem);
4. Execute imediatamente a próxima ação sem re-investigar o que já foi provado.

---

## 4. Consolidação Semântica na Conclusão (`COMPLETE` ➔ `ai-memory` ➔ Archive)

Quando uma tarefa persistente atingir o estado `COMPLETE`:
1. **Promova o Conhecimento Durável (`ai-memory` MCP):**
   - Extraia da Seção 5 (*Decisions & Trade-offs*) e da Seção 6 (*Fatos Observados* e *Abordagens Descartadas*) qualquer regra de negócio, restrição de integração/schema ou *gotcha* que seja útil para tarefas futuras no mesmo domínio.
   - Grave ou atualize a página correspondente via `memory_write_page` ou `memory_patch_page` (sempre passando `workspace` e `project` definidos em `.ai-memory.toml`):
     - Decisões/ADRs: `decisions/<slug>.md` (`kind: "decision"`, `tier: "semantic"`, `pinned: true`);
     - Regras de subsistema e armadilhas: `concepts/<dominio>.md` (`kind: "gotcha"` ou `"concept"`, `tier: "semantic"`).
2. **Arquive a Spec Concluída:**
   - Execute `python3 antigravity-prompts-v3/scripts/archive-task.py <task-id> --apply` (ou `--all-completed --apply`), que sincroniza automaticamente o resumo estruturado da spec em `decisions/spec-<task-id>.md` no `ai-memory` e move os arquivos de `specs/` para `docs/archive/specs/`.
