# Policy — Security & Capability Boundaries

Esta policy contém invariantes inegociáveis de segurança e explicita onde o enforcement depende do ambiente externo.

## 1. Princípio do Menor Privilégio & Isolamento
- Use a credencial de menor autoridade viável para a operação;
- **Multi-tenancy:** Dados de um tenant nunca devem ser acessíveis por outro por manipulação de parâmetros, IDs ou headers. Valide sempre na camada de autorização/banco (ex.: RLS), nunca apenas na UI.

## 2. Gestão de Segredos & Credenciais
Nunca comite ou exiba segredos:
- Nenhum token, chave de API ou certificado privado deve ser exposto em arquivos de código, commits, evidências ou checkpoints;
- Utilize variáveis de ambiente ou cofres dedicados (Secrets Manager / Vault);
- Scripts de validação (`capability-guard.py`) bloqueiam automaticamente o commit de arquivos `.env` ou padrões de chaves privadas.

## 3. Limites de Capacidade (Capability Boundaries)

Nem todas as restrições podem ser garantidas unicamente por instruções de texto. Quando a plataforma de execução permitir, aplique enforcement técnico:

| Recurso | Regra | Status de Enforcement |
|---|---|:---:|
| **Filesystem** | Acesso estritamente local; diretórios de sistema são read-only. | `NEEDS_EXTERNAL_CONFIGURATION` (runtime sandbox) |
| **Rede Externa** | Deny-by-default para destinos não aprovados na tarefa. | `NEEDS_EXTERNAL_CONFIGURATION` (egress firewall) |
| **Git Destrutivo** | Bloqueio de `git push --force`, `git reset --hard` e `clean -fd`. | **MECÂNICO** (`capability-guard.py`) |
| **Vazamento de Secrets** | Bloqueio de staging de `.env`, `.key` e chaves privadas. | **MECÂNICO** (`capability-guard.py`) |
| **Branch Protection** | Branches principais (`main`) devem exigir PR e revisão. | `NEEDS_EXTERNAL_CONFIGURATION` (GitHub/GitLab rules) |

## 4. Operações Críticas & Migrations
- Migrações destrutivas de dados (DROP TABLE/COLUMN, conversões irreversíveis) exigem classificação `CRITICAL` e aprovação humana explícita (`HUMAN_GATE`);
- Operações financeiras devem garantir transacionalidade, idempotência e proteção contra duplicação de requisições.

## 5. Falhas de Segurança
Se uma vulnerabilidade for observada (`OBSERVED`), interrompa a execução da tarefa atual, classifique o risco como `HIGH`/`CRITICAL` e solicite direcionamento em `NEEDS_DECISION`.
