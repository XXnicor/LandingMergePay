---
name: component-deep-analyzer
description: >
  Procedimento de engenharia reversa e dissecação profunda de um componente ou módulo específico.
  Extrai regras de negócio, fluxos de dados, contratos de endpoints e lacunas de teste com referências exatas.
---

# Procedimento — Análise Profunda de Componente

## 1. Escopo & Limites de Capacidade
- **Modo:** Estritamente `READ-ONLY`.
- **Limitação:** Proibida qualquer mutação de código, refatoração, edição de testes ou criação de patches durante a análise.
- **Saída permitida:** Somente artefatos de documentação/auditoria em `docs/architecture/audits/componentes/` ou `specs/<task>/`.

---

## 2. Objetivo Operacional
Dissecar um componente específico selecionado na triagem para:
- Mapear a sequência exata de fluxo de dados (entrada ➔ validação ➔ domínio ➔ mutação/persistência ➔ saída).
- Extrair todas as regras de negócio e restrições de domínio com localização exata (`arquivo:linha`).
- Mapear endpoints, handlers, eventos ou comandos expostos.
- Avaliar a cobertura e qualidade dos testes existentes, detectando falsos-verdes e oráculos fracos.
- Identificar fragilidades transacionais, concorrência desprotegida e supressão silenciosa de erros.

---

## 3. Entradas Relevantes
- Caminho relativo do diretório ou módulo alvo (ex: `src/domain/billing/`).
- Arquivos de implementação, schemas, repositórios, controllers e oráculos de teste associados.

---

## 4. Procedimento de Execução
1. **Rastreamento de Fluxo:** Acompanhar a requisição desde o ponto de entrada até o armazenamento e resposta.
2. **Catalogação de Regras:** Identificar condicionais, invariantes de negócio e validações.
3. **Auditoria de Testes:** Inspecionar asserções nos testes para verificar se testam o mecanismo real ou apenas mocks superficiais.
4. **Mapeamento de Interfaces:** Listar contratos públicos ou internos exportados.
5. **Geração do Relatório:** Consolidar no template padrão.

---

## 5. Template de Relatório
Salvar em `docs/architecture/audits/componentes/<nome-do-componente>.md` ou `specs/<task>/componente-<nome-do-componente>.md`:

```markdown
# Análise Profunda do Componente: `<nome-do-componente>`

## 1. Sumário & Papel de Domínio
Finalidade do componente no sistema e principais responsabilidades.

## 2. Fluxo de Dados Observado
Sequência ponta a ponta do ciclo de vida da requisição/dados com arquivos e funções chave.

## 3. Regras de Negócio & Invariantes
| ID | Tipo | Regra de Negócio | Localização (`arquivo:linha`) | Severidade se Falhar |
|---|---|---|---|:---:|
| RN1 | Validação / Negócio | ... | `src/...:42` | Alta / Média |

## 4. Interfaces, Contratos & Dependências
- **Interfaces Expostas:** Endpoints, eventos ou classes públicas.
- **Dependências Externas:** Clientes de banco, APIs de terceiros, filas.

## 5. Qualidade de Testes & Fragilidades
- **Cobertura Real vs Mock:** Análise de asserções nos testes existentes.
- **Pontos Frágeis:** `catch` vazio, concorrência, transações parciais observadas no código.
```

---

## 6. Regras de Rigor
- Todo achado deve referenciar `arquivo:linha` relativo.
- Distinção explícita entre `OBSERVED` e `INFERRED`.
- Nunca prescrever refatorações especulativas fora do escopo do relatório.
