# Policy — Verification & Evidence

## Objetivo

Garantir que a força da conclusão nunca exceda a força da evidência observável.

## 1. Hierarquia de Evidência

Da mais forte para a mais limitada:
1. Teste determinístico executado que cobre o mecanismo real;
2. Teste de integração / contrato / boundary;
3. Checagem estática, de tipos e linters;
4. Execução E2E / smoke controlada;
5. Leitura e inspeção de código e schema;
6. Inferência / dedução lógica.

## 2. Pirâmide de Verificação Proporcional

### LOW (Auto)
- Teste focal ou linter do trecho alterado;
- Inspeção cuidadosa do `git diff`.
- Verificação executada pelo próprio worker.

### MEDIUM (Guarded)
- Teste focal e asserção de não-regressão em componentes adjacentes;
- Typecheck e linter completo da área afetada;
- Inspeção de diff.

### HIGH (Human Gate + Independent Verifier)
- Baseline prévia capturada antes da mudança;
- Testes focais e validação de boundaries de segurança/dados;
- **Independent Verifier:** agente ou fase isolada em modo `READ-ONLY` com foco cético em falsificar a solução através de edge cases;
- Review adversarial do diff;
- Human gate aprovado.

### CRITICAL (Human Gate + Recovery Plan)
- Tudo de `HIGH` mais:
- Plano de rollback e recuperação explicitamente documentado e testado;
- Execução em ambiente de sandbox / staging / dry-run prévia à produção.

## 3. Testes de Governança / ADR & Testes de Propriedades

Sempre que uma regra arquitetural ou de negócio se repetir, desloque-a da prosa para oráculos executáveis rápidos:

- **Testes Estruturais e de Governança (`test:governance` / `test:adr` / `pgTAP`):**
  - Codifique invariantes do repositório em testes determinísticos rápidos (`< 1s`), tais como: toda tabela possui RLS ativo, rotas privadas exigem middleware de autenticação, direção de imports entre pacotes é respeitada, `.gitignore` bloqueia segredos e binários.
  - Em projetos TypeScript/Node, prefira gates determinísticos de código morto e complexidade intra-arquivo no CI (`knip` para exports/arquivos órfãos, `noUnusedLocals`/`noUnusedParameters` no `tsconfig` e limites de `complexity`/`max-lines-per-function` no linter) em vez de depender apenas de revisão textual.
  - Regra mecânica em suíte de governança vale mais que parágrafos extras em `AGENTS.md`.
- **Property-Based & Invariant Testing (Anti-Viés de Happy Path):**
  - Quando o mesmo agente escreve o código e os testes unitários de exemplo, há alto risco de viciar ambos no caminho feliz.
  - Para motores determinísticos — cálculos financeiros (multas, pro-rata, juros, repasses), regras comerciais (churn, reposição, scoring) e parsers/normalizadores — adicione testes baseados em propriedades/invariantes (ex.: `fast-check` em TS, `Hypothesis` em Python, `pgTAP` no banco) cobrindo valores extremos, arredondamento de centavos, idempotência e entradas malformadas.

## 4. Proteção contra Self-Verification & Falsos-Verdes

O worker é terminantemente proibido de mascarar falhas para parecer verde:
- **Test weakening:** Proibido introduzir `.skip`, `@pytest.mark.skip`, `xit` ou asserções tautológicas (`expect(true).toBe(true)`, `assert True`);
- **Mock circular:** Proibido criar mock da própria lógica de negócio que deveria ser testada;
- **Manipulação de oráculo:** Proibido alterar fixtures ou dados de teste meramente para coincidir com uma implementação defeituosa;
- **Alteração de avaliadores:** Proibido modificar scripts em `evals/` durante uma tarefa avaliada.
Qualquer alteração em arquivos de teste deve ser demonstrada no diff como evolução legítima do contrato.

## 5. Enforcement Mecânico

A integridade do diff é verificada automaticamente via:
```bash
python3 scripts/capability-guard.py --diff
```
Se violações forem detectadas (incluindo SQL procedural em migrations sem `-- harness-allow: procedural-sql: <motivo>` aprovado), o estado `COMPLETE` é imediatamente bloqueado. Avisos (`WARN`) de inflação de arquivos criados exigem revisão explícita na poda pós-verde.

## 6. Critérios para Estado `COMPLETE`

Não declare `COMPLETE` se:
- Qualquer critério de aceite não foi demonstrado por teste executado;
- A poda pós-verde (*Refactor-to-Delete*) e a inspeção linha a linha do `git diff` não foram executadas;
- Restam erros de compilação, tipos ou lint;
- A conclusão depende de "funciona na minha mente" sem evidência de terminal.
