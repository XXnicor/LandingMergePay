---
name: architectural-analyzer
description: >
  Procedimento de auditoria e mapeamento arquitetural macroscópico de codebase.
  Identifica acoplamento sistêmico, boundaries, integrações externas e pontos únicos de falha.
---

# Procedimento — Análise Arquitetural Macroscópica

## 1. Escopo & Limites de Capacidade
- **Modo:** Estritamente `READ-ONLY`.
- **Limitação:** Proibida qualquer mutação de código, refatoração, edição de testes ou alteração de arquivos de produto.
- **Saída permitida:** Somente artefatos de documentação/auditoria em `docs/architecture/audits/` ou `specs/<task>/`.

---

## 2. Objetivo Operacional
Executar varredura estrutural sistemática para:
- Mapear a topologia de diretórios, módulos e padrões arquiteturais presentes.
- Mapear acoplamento aferente ($Ca$: dependências de entrada) e eferente ($Ce$: dependências de saída).
- Catalogar integrações externas (bancos de dados, filas, APIs, webhooks).
- Identificar riscos estruturais e Pontos Únicos de Falha (SPOF).
- Mapear fronteiras de segurança observadas (auth, multi-tenancy, gestão de segredos).

---

## 3. Entradas Relevantes
- Código-fonte e manifestos de dependência (`package.json`, `go.mod`, `Cargo.toml`, `pyproject.toml`, etc.).
- Configurações de runtime/infra: `Dockerfile`, `docker-compose.yml`, pipelines CI.
- Schemas e migrações de banco de dados.

---

## 4. Procedimento de Execução
1. **Inspeção de Topologia:** Analisar árvore de diretórios e identificar camadas/módulos.
2. **Varredura de Dependências:** Mapear fluxo de chamadas e imports entre módulos.
3. **Mapeamento de Integrações:** Localizar clientes de banco, SDKs externos e endpoints de fronteira.
4. **Triagem de Riscos:** Identificar módulos com acoplamento desproporcional ou ausência de fallback.
5. **Geração do Relatório:** Consolidar no template padrão.

---

## 5. Template de Relatório
Salvar em `docs/architecture/audits/arquitetura-geral.md` (auditoria global) ou `specs/<task>/discovery-arquitetural.md`:

```markdown
# Relatório de Análise Arquitetural Macroscópica

## 1. Sumário Executivo
Visão geral da topologia e stack tecnológica observada.

## 2. Padrão Estrutural & Topologia
Camadas e organização de pastas detectadas.

## 3. Componentes Críticos & Acoplamento
| Componente | Localização | $Ca$ (Entrada) | $Ce$ (Saída) | Papel Estrutural |
|---|---|:---:|:---:|---|
| ... | `src/...` | ... | ... | ... |

## 4. Integrações Externas & Boundaries
| Integração | Tipo | Localização | Finalidade | Risco |
|---|---|---|---|:---:|
| ... | Banco / API / Fila | `...` | ... | ... |

## 5. Riscos Estruturais & SPOF Observados
- **Risco 1:** Descrição, evidência em arquivo:linha e impacto sistêmico.

## 6. Próximos Passos Recomendados
- Componentes sugeridos para análise microscópica (máximo 2 a 5).
```

---

## 6. Regras de Rigor
- Todo fato deve ser classificado como `OBSERVED` (comprovado por arquivo e linha) ou `INFERRED`.
- Nunca inventar padrões sem evidência explícita em arquivos reais.
- Utilizar sempre caminhos relativos ao repositório.
