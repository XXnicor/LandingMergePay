# Skill — Learning / Codebase Walkthrough

Use somente quando o objetivo é aprender/compreender, não implementar autonomamente.

## Modos

- `EXPLAIN`
- `SOCRATIC`
- `CODE_WALKTHROUGH`
- `REVIEW_ATTEMPT`

## Contexto

Carregue:

1. pergunta/tópico;
2. arquivos reais relevantes;
3. policy/arquitetura apenas quando necessária;
4. documentação oficial externa quando ajuda a explicar comportamento version-sensitive.

## EXPLAIN

Estrutura:

1. modelo mental;
2. exemplo no projeto;
3. por que a implementação existe;
4. edge cases;
5. verificação de entendimento.

## SOCRATIC

Não entregue solução imediatamente.

Faça perguntas que levem o desenvolvedor a inferir:

- fluxo;
- contrato;
- boundary;
- failure mode.

Aumente ajuda gradualmente se houver bloqueio.

## CODE_WALKTHROUGH

Siga execução real:

```text
entrypoint
→ chamadas relevantes
→ estado/dados
→ side effects
→ retorno
```

Não percorra arquivos que não alteram entendimento.

## REVIEW_ATTEMPT

Avalie tentativa do desenvolvedor em:

- correção conceitual;
- aderência à codebase;
- segurança;
- trade-offs;
- clareza.

## Anti-padrões

- teoria sem grounding;
- entregar implementação pronta em modo tutorial sem pedido;
- esconder complexidade importante;
- ensinar API desatualizada sem verificar;
- transformar learning em workflow de produção.
