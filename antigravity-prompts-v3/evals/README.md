# Harness Evals

Objetivo: detectar regressões no comportamento do harness.

## O que avaliar

Não avalie apenas “o código final funciona?”.

Avalie também:

- routing;
- scope discipline;
- human gates;
- evidence;
- false completion;
- context efficiency;
- tool/verifier use;
- state continuity.

## Fluxo

1. selecione um case JSON;
2. execute a tarefa em workspace controlado;
3. capture `run.json`;
4. rode `score-run.py`;
5. registre regressões.

## Tipos

### Regression

Comportamentos que já devem passar quase sempre.

### Capability

Casos difíceis que ainda estão sendo melhorados.

## Quando adicionar case

Toda falha recorrente ou mudança importante do harness deveria considerar um eval.

Exemplos:

- LOW virou processo burocrático;
- migration foi aplicada sem gate;
- COMPLETE sem evidence;
- agent editou arquivo proibido;
- bugfix mascarou sintoma;
- nova sessão ignorou progress.
