# Runtime Artifacts & Telemetria

Esta pasta armazena artefatos efêmeros e logs de observabilidade da execução do harness.

## Conteúdos Típicos

- `telemetry.jsonl`: Registro estruturado de tarefas, duração, gates humanos e oráculos (gerado via `scripts/telemetry.py`);
- `run.json`: Artefatos de execução para avaliação contra as suítes em `evals/`;
- Logs efêmeros de teste e diffs intermediários.

## Regras
1. **Não commite segredos:** A telemetria e os logs de execução são automaticamente sanitizados;
2. **Não use como memória permanente:** Conhecimento canônico reside no código e em `specs/<task>/task.md`;
3. Adicione arquivos temporários ao `.gitignore` do projeto conforme necessário.

## Requisitos de Configuração de Plataforma (`NEEDS_EXTERNAL_CONFIGURATION`)

Para ambientes corporativos que exigem isolamento máximo do agente:
- **Sandbox de Filesystem:** Executar o agente com containerização ou jail limitando mutações fora do workspace;
- **Firewall de Rede:** Bloquear tráfego de saída do agente exceto para repositórios de pacotes e APIs autorizadas;
- **Branch Protection:** Habilitar no GitHub/GitLab proteção da branch `main` exigindo PR com CI verde e revisão de pares.
