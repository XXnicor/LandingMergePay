# Task — voicewoven-mergepay-landing: Voicewoven Mergepay Landing

**State:** `COMPLETE`  
**Risk:** `MEDIUM`  
**Surface:** `KNOWN_SURFACE`  
**Reversibility:** `EASY`

---

## 1. Intent & Desired Outcome
- **Problem:** O repositório `LandingMergePay` não possuía código de aplicação; o usuário solicitou aplicar o layout, ritmo editorial e sistema visual de `https://voicewoven.app` (extraídos via `reverse-engineering-saas`) à landing page da **MergePay** (gateway e orquestrador de pagamentos BR), respeitando os critérios anti-slop e de UI viva do `design-taste-frontend`.
- **Desired Outcome:** Aplicação **Vite + React + TypeScript** funcional, bilíngue (`PT-BR` / `EN`), com alternância de tema (`dark`/`light`), todas as 10 seções estruturais do `voicewoven.app` adaptadas em *clean room* para pagamentos, UI interativa em HTML vivo, zero taxas/provas inventadas e validação limpa de build, tipagem, `copy-lint` e renderização visual no navegador.

---

## 2. Acceptance Criteria
- [x] AC1: Blueprint reverso `[obs]` e barreiras de produção (`BR-001..BR-005`) documentados em `docs/re-voicewoven-mergepay.md`.
- [x] AC2: Build de produção (`npm run build`) e checagem estrita de tipos (`npm run typecheck`) passam com zero erros.
- [x] AC3: Seções espelham a arquitetura de `voicewoven.app` (header, hero + console vivo, medidores duplos determinísticos, timeline 5 etapas, splits alternados + grid 2x2, banda `.loom` verde-escura com razão monospace, matriz 3 colunas, onboarding central, histórico da API e rodapé) com seletor PT-BR/EN funcional.
- [x] AC4: Validação `copy-lint.mjs` sem FAILs (`0 FAIL, 0 WARN`), zero overflow horizontal em `1440px`/`768px`/`390px` e `bash scripts/verify-baseline.sh` passando (`BASELINE_VERIFY=PASS`).

---

## 3. Constraints & Non-Goals
- **Non-Goals:** Integração real com adquirentes/SPI, criação de backend ou persistência de conta.
- **Constraints:** Clean-room estrito (sem ativos ou copy do `voicewoven.app`); sem taxas percentuais ou estatísticas inventadas; zero violet/lavender; zero scroll-jacking.

---

## 4. Execution Plan
| Unidade | Objetivo | Arquivos / Símbolos (`MODIFY` / `CREATE`) | Oráculo de Verificação | Risco | Gate |
|---|---|---|---|---|---|
| U1 | Blueprint reverso e scaffold Vite/TS | `CREATE: docs/re-voicewoven-mergepay.md, package.json, tsconfig.json, vite.config.ts, index.html, public/favicon.svg, src/styles/*` | `npm install` | LOW | Auto |
| U2 | Conteúdo bilíngue e componentes de UI viva | `CREATE: src/content/copy.ts, src/components/*, src/App.tsx, src/main.tsx` | `npm run typecheck && npm run build` | MEDIUM | Guarded |
| U3 | Validação visual, copy-lint e harness | `dist/index.html`, `copy-lint.mjs`, `verify-baseline.sh`, browser audit | `PASS` em todos os oráculos | LOW | Auto |

---

## 5. Decisions & Trade-offs
| ID | Decisão | Alternativas Rejeitadas | Motivação / Consequência |
|---|---|---|---|
| D1 | Vite + React + TypeScript | HTML estático puro / Next.js | Escolha do usuário para modularidade e tipagem forte. |
| D2 | Fidelidade ao layout Voicewoven + regras anti-slop `design-taste-frontend` | Kit rígido `100svh` do `tasteskill` | Preserva estética editorial, escala tipográfica e fluxo vertical do Voicewoven com UI viva em HTML. |
| D3 | Domínio Gateway BR bilíngue PT-BR/EN sem taxas inventadas | Gateway global só EN / tabela de taxas fictícias | Conformidade com `copy.md` e posicionamento técnico honesto. |

---

## 6. Progress & Checkpoint
- **Fase Atual:** Verification & Close
- **Unidade Ativa:** U3
- **Fatos Observados (`OBSERVED`):**
  - `voicewoven.app` auditado em `1440x900` (10 seções, dual dark/light, `--loom: #0c4741`, 4 dye accents, `.wrap` 1180px).
  - Correção aplicada em `src/styles/layout.css` (`min-width: 0` nos filhos de CSS Grid) eliminando clipping em `.loom` a `390x844`.
- **Próxima Ação Concreta:** Arquivar spec concluída e finalizar entrega.

---

## 7. Verification & Evidence
- [x] Compilação / Typecheck: `PASS`
- [x] Testes focais e não-regressão: `PASS` (`copy-lint.mjs` + inspeção visual/DOM `1440x900`, `768x1024`, `390x844`)
- [x] Poda pós-verde & Diff inspecionado: `PASS`
- [x] Independent Verifier (HIGH/CRITICAL): `N/A`
- **Evidência Operacional:**
  ```text
  comando: npm run typecheck && npm run build
  resultado: exit 0 (dist/index.html 1.58 kB, css 23.44 kB, js 269.93 kB em 849ms)
  escopo provado: Tipagem TypeScript estrita e bundle de produção Vite após última edição.

  comando: node .agents/skills/design-taste-frontend/scripts/copy-lint.mjs .../copy-extract.txt --kind software
  resultado: 0 FAIL, 0 WARN (2899 words)
  escopo provado: Ausência de slop words, frases prontas ou tics em copy.ts.

  comando: bash scripts/verify-baseline.sh
  resultado: HARNESS_VERIFY=PASS | BASELINE_VERIFY=PASS
  escopo provado: Integridade do harness, contexto gerado sincronizado e zero segredos rastreados.
  ```
