---
name: landingmergepay-context
description: Contexto arquitetural, domínio de negócio, tabelas, contratos e comandos de validação do projeto landingmergepay. Ative quando precisar de visão holística dos módulos do sistema.
---

# Contexto do Projeto — landingmergepay

## 1. Visão Geral & Domínio
- Descreva aqui o objetivo central do produto, perfis de usuário/tenants e regras críticas de negócio.

## 2. Stack & Fronteiras Arquiteturais
- Consulte `antigravity-prompts-v3/generated/stack.md` para pacotes detectados automaticamente.
- Documente aqui fronteiras específicas (ex.: pacote compartilhado de schemas, políticas de isolamento multi-tenant/RLS, filas assíncronas).

## 3. Comandos Canônicos de Verificação
- **Baseline de Segurança:** `bash scripts/verify-baseline.sh`
- **Integridade do Harness:** `bash antigravity-prompts-v3/scripts/verify-harness.sh`
- **Typecheck / Build / Testes:** registre aqui os comandos oficiais conforme a stack.
