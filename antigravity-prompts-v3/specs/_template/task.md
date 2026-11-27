# Task — <task-id>: <title>

**State:** `READY` | `IN_PROGRESS` | `BLOCKED` | `NEEDS_DECISION` | `COMPLETE`  
**Risk:** `LOW` | `MEDIUM` | `HIGH` | `CRITICAL`  
**Surface:** `KNOWN_SURFACE` | `UNCERTAIN_SURFACE`  
**Reversibility:** `EASY` | `MODERATE` | `HARD`  

---

## 1. Intent & Desired Outcome
- **Problem:** Qual problema observável ou necessidade de negócio existe?
- **Desired Outcome:** Que comportamento observável passa a ser verdade após a conclusão?

---

## 2. Acceptance Criteria
- [ ] AC1: Critério verificável observável
- [ ] AC2: Critério de não-regressão / boundary

---

## 3. Constraints & Non-Goals
- **Non-Goals:** O que está explicitamente fora de escopo?
- **Constraints:** Regras de negócio, segurança, compatibilidade e performance.

---

## 4. Execution Plan
| Unidade | Objetivo | Arquivos / Símbolos (`MODIFY` / `CREATE`) | Oráculo de Verificação | Risco | Gate |
|---|---|---|---|:---:|:---:|
| U1 | ... | `MODIFY: path/to/file` | `npm test / pytest ...` | LOW | Auto |
| U2 | ... | `CREATE: path/to/file (motivo)` | `...` | MEDIUM | Guarded |

---

## 5. Decisions & Trade-offs
| ID | Decisão | Alternativas Rejeitadas | Motivação / Consequência |
|---|---|---|---|
| D1 | ... | ... | ... |

---

## 6. Progress & Checkpoint
- **Fase Atual:** Discovery | Planning | Implementation | Verification | Review
- **Unidade Ativa:** U1
- **Fatos Observados (`OBSERVED`):**
  - ...
- **Abordagens Descartadas / Falhas Conhecidas:**
  - ...
- **Próxima Ação Concreta:**
  - ...

---

## 7. Verification & Evidence
- [ ] Compilação / Typecheck: `PASS`
- [ ] Testes focais e não-regressão: `PASS`
- [ ] Poda pós-verde & Diff inspecionado (`git diff` enxuto, sem código morto/uso único): `PASS`
- [ ] Independent Verifier (HIGH/CRITICAL): `N/A | PASS`
- **Evidência Operacional:**
  ```text
  comando: ...
  resultado: ...
  escopo provado: ...
  ```
