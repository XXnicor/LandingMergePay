# Reverse Engineering & Domain Adaptation Blueprint — Voicewoven → MergePay

> **Método:** `reverse-engineering-saas` (Nível L4 — Observe-Only, zero escrita externa) + `design-taste-frontend` (anti-slop, UI viva em HTML, micro-interações silenciosas).
> **Origem inspecionada:** `https://voicewoven.app/` (`1440×900`, `styles.css?v=c4d4d368`, `home.js?v=c4d4d368`).
> **Alvo construído:** Landing page institucional e técnica da **MergePay** (gateway e orquestrador de pagamentos BR com suporte bilíngue `PT-BR` / `EN`).

---

## 1. Charter & Clean-Room Attestation (`00-charter`)

- **Escopo:** Extrair a arquitetura espacial, escala tipográfica, ritmo vertical, sistema de cores dual (`dark`/`light`) e gramática editorial do `voicewoven.app`, reconstruindo 100% do código, ativos gráficos, UI demonstrativa e textos em sala limpa (*clean room*) para o domínio de infraestrutura de pagamentos.
- **Regra Clean-Room:** Nenhum código-fonte, imagem `.webp`, ícone, logotipo ou texto do `voicewoven.app` foi copiado. Toda a interface demonstrativa do gateway é renderizada como **HTML/CSS vivo e interativo**, e toda a copy segue o registro `technical-dry` (`copy-registers.md` §2) sem métricas ou taxas inventadas.

---

## 2. Tokens Estruturais Observados (`[obs]`)

| Categoria | Evidência Observada em `voicewoven.app` | Adaptação na MergePay |
|---|---|---|
| **Display / Títulos** | `[obs]` `'Newsreader', Charter, Georgia, serif` — H1 `clamp(44px, 7.4vw, 92px)` peso `500`, `lh: 0.98`, `tracking: -0.03em`; H2 `clamp(32px, 4.4vw, 52px)`, `lh: 1.05`, `max-width: 18ch` | Mantido com `Newsreader` (`opsz` 60–72) carregado via Google Fonts `display=swap`. Zero eyebrows em caixa alta. |
| **Corpo & Controles** | `[obs]` Sans-serif `17px` (`lh: 1.55`), hero lede `21px` (`max-width: 34rem`), section lede `18px`, botões pill `999px` | `Hanken Grotesk` (`400`, `500`, `600`), controles com alvo de toque mínimo `44px` em telas móveis. |
| **Monospace** | `[obs]` `13.5px` (`lh: 1.75`) para árvore de arquivos em `.loom` e `12px` para hashes SHA-256 | `JetBrains Mono` para payload de eventos/ledger, headers `Idempotency-Key` e validação HMAC-SHA256. |
| **Paleta Dual** | `[obs]` Dark `#161618` / `#1e1e21` + banda `--loom: #0c4741`; Light `#ffffff` / `#f6f6f7` + `--loom: #0f5b52` | Mantida com contraste AA reforçado em `--ink-3` e alternância em tempo real Dark/Light no cabeçalho. |
| **Dye Accents (4)** | `[obs]` `--verdigris` (`#4cc3ae`), `--madder` (`#e07a6a`), `--woad` (`#8aa3e2`), `--weld` (`#e3b04b`) | Semântica de trilhas financeiras: Verdigris = Pix / Liquidação; Woad = Cartão multi-adquirente; Weld = Roteamento / Homologação; Madder = Cobrança / Limites operacionais. |
| **Container `.wrap`** | `[obs]` `max-width: 1180px`, `--gutter: clamp(16px, 4vw, 48px)` (`1084px` úteis a `1440px`), divisórias `1px solid var(--hair)` | Mantido integralmente, garantindo bordas esquerda e direita alinhadas em `1440px`, `1024px`, `768px` e `390px`. |

---

## 3. Mapeamento Seção a Seção (Voicewoven → Domínio Gateway de Pagamentos)

| # | Estrutura `voicewoven.app` (`[obs]`) | Equivalente Funcional na **MergePay** |
|---|---|---|
| **0** | **Header estático (`68px`)**: marca + links planos + `<details>` idioma + CTA pill | Marca `MergePay` (marca gráfica de trilhas convergentes) + âncoras (`Como funciona`, `Arquitetura`, `Versões`) + seletor `<details>` `PT-BR / EN` + alternador de tema + botão `Criar conta`. |
| **1** | **Hero editorial + Janela completa (`1084px`)**: H1 serif curto com ponto final + lede + 2 pills + nota técnica + janela nativa | H1 `"Pagamentos que fecham com o razão."` + lede técnico sobre Pix, cartão, boleto e split na mesma API + CTAs `Criar conta` e `Como funciona` + **Console Operacional interativo em HTML vivo** (filtro por meio de pagamento, seleção de cobrança, trilha de captura/split e webhook assinado). |
| **2** | **Split `1fr / 1fr` (`.nobot`) + 2 medidores de 48 barras determinísticas** | `"Duas trilhas, nenhum redirecionamento."` — Checkout transparente direto no domínio do lojista; à direita, 2 medidores determinísticos de 48 barras (LCG PRNG semeado): **Pix direto (SPI)** em `--verdigris` e **Cartão com retentativa** em `--woad`, com nota operacional alinhada às barras. |
| **3** | **Timeline vertical de 5 etapas (`#how`)**: círculos `40px` contornados nas 4 cores + fio tracejado `2px` + H3 serif `15rem` + descrição `1fr` | Fluxo transacional `"Da intenção de compra ao repasse liquidado."`: `1. Cobrar` (idempotência), `2. Rotear` (retentativa entre adquirentes), `3. Confirmar` (antifraude e 3DS seletivo), `4. Dividir` (split por recebedor), `5. Conciliar` (eventos assinados e arquivo de liquidação). |
| **4** | **2 Feature Splits alternados (`5fr/7fr` e `7fr/5fr`) + Grid `2×2` (`.smalls`)** | **Split 1:** Regra de Split de Recebedores (painel vivo com divisão entre plataforma, vendedor e retenção de chargeback). **Split 2 (invertido):** Roteamento e Retentativa sem duplicar cobrança (painel vivo de cascata adquirente A → B preservando `Idempotency-Key`). **Grid 2×2:** Chaves de idempotência, Estorno parcial no Pix e cartão, Conciliação diária exportável, Sandbox sem conta bancária. |
| **5** | **Banda full-bleed verde-profundo (`.loom`, `#0c4741`)**: prosa + `<dl>` à esquerda, árvore monospace à direita | `"Cada centavo rastreável na sua infraestrutura."` — Prosa sobre segregação contábil, tokenização de cartão fora do servidor do cliente e webhooks HMAC + `<dl>` (`Pix e Boleto`, `Cartão`, `Webhooks`) + card monospace exibindo o envelope real de eventos e razão (`evt_01j9...`, `ledger/`, `splits.json`, cabeçalho `MergePay-Signature`). |
| **6** | **Matriz de Status em 3 colunas (`#status`)**: sublinhados de `2px` em verdigris, weld e madder | `"Onde estamos hoje."` — **Em produção hoje** (`--verdigris`, 10 itens reais de API/checkout/split), **Em homologação** (`--weld`, Pix Automático recorrente e antecipação D+0 automática), **Bom saber** (`--madder`, transparência explícita sobre limites: disputa de MED no Pix, liquidação bancária em dias úteis, exigência de CNPJ ativo para produção). |
| **7** | **Bloco Central de Onboarding (`#get`)**: ícone `96×96`, H2, pill CTA, metadados, `<details>` verificação e `<dl>` requisitos | `"Sua próxima cobrança, conciliada."` — Ícone `96×96` MergePay, CTA `Criar conta no sandbox`, metadados da API REST (`API v2 · JSON + HMAC-SHA256 · Chaves de teste imediatas`), `<details>` expansível com comando real de verificação HMAC-SHA256 de webhook, e `<dl>` de 4 requisitos (`Cadastro`, `Integração`, `Segurança`, `Liquidação`). |
| **8** | **Histórico de Versões (`#releases`)**: artigos empilhados com badge `Estável` e `<details>` | `"Cada versão da API, registrada."` — Histórico técnico de releases da API e SDKs (`2026.11`, `2026.09`, `2026.06`) com notas de engenharia expansíveis, contratos de compatibilidade e hash de schema OpenAPI. |
| **9** | **Footer editorial (`.foot`)**: créditos técnicos, marcas registradas, links planos e linha de idiomas | Nota institucional MergePay, aviso legal (`Pix é marca registrada do Banco Central do Brasil`), navegação âncora/documentação e alternador direto `Português (Brasil)` / `English`. |

---

## 4. Barreiras de Produção Mapeadas (`clone/barriers` — Domínio Pagamentos BR)

Para levar a operação completa do gateway retratado na landing page ao ar em produção no mercado brasileiro:

- **`BR-001` — Certificação PCI DSS v4.0 (`blocks launch`)**: Tokenização e tráfego direto de PAN/CVV exigem certificação PCI DSS Nível 1/2 ou uso de cofre certificado isolado via *hosted fields* / *iframe* antes do primeiro cartão em produção.
- **`BR-002` — Participação no Arranjo Pix / BACEN (`blocks feature` / `adds lead time`)**: Liquidação direta no SPI exige licença de Instituição de Pagamento (IP) ou contrato de participante indireto via BaaS/liquidante autorizado pelo Banco Central do Brasil.
- **`BR-003` — Subadquirência, CIP/SLC e Agenda de Recebíveis (`blocks launch`)**: Operar split de cartão de crédito no Brasil exige registro e liquidação centralizada na câmara registradora (CERC / Nuclea / TAG) e conformidade com a Resolução BCB nº 264.
- **`BR-004` — Homologação Multi-Adquirente e 3DS 2.2 (`adds lead time`)**: Conectores diretos (ex.: Cielo, Rede, Stone, Adyen) demandam certificação técnica individual de mensageria, tabelas BIN e fluxo 3DS 2.2.
- **`BR-005` — KYC/KYB, PLD/FT e LGPD (`blocks launch`)**: Onboarding de sublojistas para produção requer verificação societária (CNPJ/QSA), monitoramento de prevenção à lavagem de dinheiro (Circular BCB 3.978) e retenção auditável de logs financeiros.
