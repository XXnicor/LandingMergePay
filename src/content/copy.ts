export type Locale = 'pt-BR' | 'en';

export interface ConsoleTransaction {
  id: string;
  merchant: string;
  method: 'pix' | 'card' | 'boleto';
  methodLabel: string;
  amount: string;
  time: string;
  status: string;
  acquirer: string;
  idempotencyKey: string;
  tracks: Array<{
    label: string;
    dye: 'verdigris' | 'woad' | 'weld' | 'madder';
    startPct: number;
    widthPct: number;
    ms: string;
  }>;
  events: Array<{
    ts: string;
    text: string;
  }>;
  splits: Array<{
    recipient: string;
    role: string;
    amount: string;
  }>;
  webhook: {
    event: string;
    httpStatus: string;
    signature: string;
  };
}

export interface PageCopy {
  meta: {
    title: string;
    description: string;
    skipLink: string;
  };
  nav: {
    how: string;
    architecture: string;
    releases: string;
    cta: string;
    langLabel: string;
    themeDark: string;
    themeLight: string;
  };
  hero: {
    h1: string;
    lede: string;
    primaryCta: string;
    secondaryCta: string;
    reqLead: string;
    reqRest: string;
  };
  console: {
    windowTitle: string;
    envBadge: string;
    filters: {
      all: string;
      pix: string;
      card: string;
      boleto: string;
    };
    railHealthTitle: string;
    rails: Array<{ name: string; state: string }>;
    queueTitle: string;
    splitHeading: string;
    webhookHeading: string;
    transactions: ConsoleTransaction[];
  };
  railsSplit: {
    h2: string;
    lede: string;
    channel1Title: string;
    channel1Sub: string;
    channel2Title: string;
    channel2Sub: string;
    note: string;
  };
  how: {
    h2: string;
    lede: string;
    steps: Array<{
      num: number;
      dye: 'madder' | 'weld' | 'woad' | 'verdigris';
      title: string;
      body: string;
    }>;
  };
  features: {
    split1: {
      h3: string;
      p1: string;
      p2: string;
      panelTitle: string;
      panelMeta: string;
      modePix: string;
      modeCard: string;
      rulesPix: Array<{ name: string; detail: string; share: string; value: string }>;
      rulesCard: Array<{ name: string; detail: string; share: string; value: string }>;
    };
    split2: {
      h3: string;
      p1: string;
      p2: string;
      panelTitle: string;
      panelKey: string;
      attempts: Array<{
        provider: string;
        outcome: string;
        code: string;
        dye: 'madder' | 'verdigris';
      }>;
    };
    smalls: Array<{
      title: string;
      body: string;
    }>;
  };
  architecture: {
    h2: string;
    p1: string;
    p2: string;
    specs: Array<{ term: string; desc: string }>;
    treeCaption: string;
  };
  status: {
    h2: string;
    lede: string;
    cols: Array<{
      title: string;
      dye: 'verdigris' | 'weld' | 'madder';
      items: string[];
    }>;
  };
  get: {
    h2: string;
    lede: string;
    cta: string;
    meta: string;
    verifySummary: string;
    verifySnippet: string;
    subNote: string;
    reqs: Array<{ term: string; desc: string }>;
  };
  releases: {
    h2: string;
    lede: string;
    stableLabel: string;
    notesSummary: string;
    verifySummary: string;
    linkDocs: string;
    linkSchema: string;
    entries: Array<{
      version: string;
      date: string;
      scope: string;
      hash: string;
      notes: string[];
    }>;
  };
  footer: {
    p1: string;
    p2: string;
    links: Array<{ label: string; href: string }>;
  };
}

export const COPY: Record<Locale, PageCopy> = {
  'pt-BR': {
    meta: {
      title: 'MergePay: gateway e orquestrador de pagamentos para software e e-commerce',
      description:
        'Processe Pix, cartão e boleto em uma API REST com roteamento entre adquirentes, split de recebedores e conciliação auditável.',
      skipLink: 'Ir para o conteúdo'
    },
    nav: {
      how: 'Como funciona',
      architecture: 'Arquitetura',
      releases: 'Versões',
      cta: 'Criar conta',
      langLabel: 'Idioma',
      themeDark: 'Escuro',
      themeLight: 'Claro'
    },
    hero: {
      h1: 'Pagamentos que fecham com o razão.',
      lede: 'A MergePay processa Pix, cartão e boleto na mesma API REST, roteia tentativas entre adquirentes e divide recebíveis antes da liquidação.',
      primaryCta: 'Criar conta',
      secondaryCta: 'Como funciona',
      reqLead: 'Para operações com CNPJ no Brasil.',
      reqRest: 'Ambiente sandbox liberado na criação da conta, sem tarifa de ativação.'
    },
    console: {
      windowTitle: 'MergePay · Console de Liquidação',
      envBadge: 'Produção BR',
      filters: {
        all: 'Todas',
        pix: 'Pix',
        card: 'Cartão',
        boleto: 'Boleto'
      },
      railHealthTitle: 'Trilhas ativas',
      rails: [
        { name: 'SPI · Pix direto', state: 'Ativo' },
        { name: 'Cartão · 2 adquirentes', state: 'Ativo' },
        { name: 'CIP · Boleto híbrido', state: 'Ativo' }
      ],
      queueTitle: 'Cobranças recentes',
      splitHeading: 'Divisão de liquidação',
      webhookHeading: 'Webhook entregue',
      transactions: [
        {
          id: 'chg_01j9k8m2',
          merchant: 'Livraria Serra Ltda',
          method: 'pix',
          methodLabel: 'Pix QR dinâmico',
          amount: 'R$ 428,90',
          time: '14:02:11',
          status: 'Liquidada',
          acquirer: 'SPI Direto',
          idempotencyKey: 'idem_serra_88412',
          tracks: [
            { label: 'Gateway', dye: 'weld', startPct: 0, widthPct: 18, ms: '34 ms' },
            { label: 'SPI · Pix', dye: 'verdigris', startPct: 18, widthPct: 44, ms: '620 ms' },
            { label: 'Split', dye: 'woad', startPct: 62, widthPct: 16, ms: '28 ms' },
            { label: 'Webhook', dye: 'madder', startPct: 78, widthPct: 22, ms: '112 ms' }
          ],
          events: [
            { ts: '14:02:11.04', text: 'Cobrança criada com chave idem_serra_88412 e QR Code expirando em 30 min.' },
            { ts: '14:02:11.69', text: 'Liquidação confirmada no SPI com identificador fim-a-fim E004169682026.' },
            { ts: '14:02:11.83', text: 'Lançamentos de split gravados no razão e evento payment.settled entregue.' }
          ],
          splits: [
            { recipient: 'Livraria Serra', role: 'Recebedor principal', amount: 'R$ 386,01' },
            { recipient: 'Plataforma Editorial', role: 'Comissão marketplace', amount: 'R$ 42,89' }
          ],
          webhook: {
            event: 'payment.settled',
            httpStatus: '200 OK · 112 ms',
            signature: 't=1795701731,v1=8c4f19e2...a07b'
          }
        },
        {
          id: 'chg_01j9k7p9',
          merchant: 'Oficina Mooca Peças',
          method: 'card',
          methodLabel: 'Crédito 3x · Visa',
          amount: 'R$ 1.290,00',
          time: '13:58:44',
          status: 'Capturada',
          acquirer: 'Rota B (retentativa)',
          idempotencyKey: 'idem_mooca_4019',
          tracks: [
            { label: 'Gateway', dye: 'weld', startPct: 0, widthPct: 12, ms: '29 ms' },
            { label: 'Rota A', dye: 'madder', startPct: 12, widthPct: 24, ms: '502 timeout' },
            { label: 'Rota B', dye: 'woad', startPct: 36, widthPct: 38, ms: '480 ms' },
            { label: 'Split', dye: 'verdigris', startPct: 74, widthPct: 26, ms: '41 ms' }
          ],
          events: [
            { ts: '13:58:44.11', text: 'Cartão tokenizado no cofre PCI; primeira tentativa enviada à adquirente A.' },
            { ts: '13:58:44.62', text: 'Timeout na adquirente A; orquestrador redirecionou para adquirente B sem duplicar.' },
            { ts: '13:58:45.14', text: 'Captura confirmada (NSU 904218) e agenda de 3 parcelas registrada na registradora.' }
          ],
          splits: [
            { recipient: 'Oficina Mooca', role: 'Recebedor principal', amount: 'R$ 1.135,20' },
            { recipient: 'Catálogo Auto', role: 'Taxa de plataforma', amount: 'R$ 154,80' }
          ],
          webhook: {
            event: 'payment.captured',
            httpStatus: '200 OK · 94 ms',
            signature: 't=1795701525,v1=3e91ab04...f12c'
          }
        },
        {
          id: 'chg_01j9k6v3',
          merchant: 'Clínica Pinheiros',
          method: 'boleto',
          methodLabel: 'Boleto híbrido (Pix)',
          amount: 'R$ 760,00',
          time: '13:41:09',
          status: 'Registrado',
          acquirer: 'CIP + QR Pix',
          idempotencyKey: 'idem_pinheiros_209',
          tracks: [
            { label: 'Gateway', dye: 'weld', startPct: 0, widthPct: 20, ms: '38 ms' },
            { label: 'CIP Registro', dye: 'woad', startPct: 20, widthPct: 45, ms: '310 ms' },
            { label: 'QR Pix', dye: 'verdigris', startPct: 65, widthPct: 20, ms: '85 ms' },
            { label: 'Webhook', dye: 'madder', startPct: 85, widthPct: 15, ms: '78 ms' }
          ],
          events: [
            { ts: '13:41:09.02', text: 'Título registrado na CIP com código de barras e QR Code Pix no mesmo documento.' },
            { ts: '13:41:09.41', text: 'Linha digitável e PDF emitidos para envio pelo sistema da clínica.' }
          ],
          splits: [
            { recipient: 'Clínica Pinheiros', role: 'Repasse integral', amount: 'R$ 760,00' }
          ],
          webhook: {
            event: 'boleto.registered',
            httpStatus: '200 OK · 78 ms',
            signature: 't=1795700469,v1=51d0c8b7...94ae'
          }
        }
      ]
    },
    railsSplit: {
      h2: 'Duas trilhas, nenhum redirecionamento.',
      lede: 'A MergePay roda o checkout dentro do seu domínio. Pix direto e cartão com retentativa entre adquirentes trafegam em trilhas independentes, sem levar o comprador para uma página externa.',
      channel1Title: 'Pix direto',
      channel1Sub: 'Liquidação SPI',
      channel2Title: 'Cartão',
      channel2Sub: 'Multi-adquirente',
      note: 'Os dados de cartão vão direto do navegador para o cofre tokenizado, fora do seu servidor.'
    },
    how: {
      h2: 'Da intenção de compra ao repasse liquidado.',
      lede: 'Você envia uma requisição assinada com chave de idempotência. A MergePay cuida do roteamento, da divisão entre recebedores e do evento final no seu sistema.',
      steps: [
        {
          num: 1,
          dye: 'madder',
          title: 'Cobrar',
          body: 'Crie cobranças de Pix, cartão ou boleto híbrido no mesmo endpoint REST. A chave de idempotência garante que uma retentativa do cliente nunca gere cobrança duplicada.'
        },
        {
          num: 2,
          dye: 'weld',
          title: 'Rotear',
          body: 'Em transações de cartão, regras por bandeira, parcela ou instabilidade redirecionam a tentativa para uma segunda adquirente no mesmo fluxo síncrono.'
        },
        {
          num: 3,
          dye: 'woad',
          title: 'Confirmar',
          body: 'A análise antifraude e o desafio 3DS 2.2 entram conforme o perfil de risco da transação, preservando a aprovação em compras recorrentes de baixo risco.'
        },
        {
          num: 4,
          dye: 'verdigris',
          title: 'Dividir',
          body: 'Defina regras de split em percentual ou valor fixo na criação da cobrança ou na captura. Cada recebedor tem saldo segregado no razão contábil.'
        },
        {
          num: 5,
          dye: 'madder',
          title: 'Conciliar',
          body: 'Cada mudança de estado dispara um webhook assinado com HMAC-SHA256 e alimenta o extrato de liquidação exportável por API ou arquivo CSV.'
        }
      ]
    },
    features: {
      split1: {
        h3: 'Split de pagamento sem planilha no fim do mês.',
        p1: 'Marketplaces e plataformas SaaS configuram a divisão entre recebedores direto no payload da cobrança. A MergePay calcula centavos de arredondamento e registra cada parte em contas separadas.',
        p2: 'Você decide quem arca com a tarifa de processamento e quem responde por eventual disputa de chargeback antes de o dinheiro ser liquidado.',
        panelTitle: 'Regra de divisão · Pedido #88412',
        panelMeta: 'Total R$ 428,90',
        modePix: 'Pix (D+0)',
        modeCard: 'Cartão (3x)',
        rulesPix: [
          { name: 'Livraria Serra Ltda', detail: 'Recebedor principal · liquidação imediata', share: '90%', value: 'R$ 386,01' },
          { name: 'Plataforma Editorial', detail: 'Comissão marketplace · arca com tarifa', share: '10%', value: 'R$ 42,89' }
        ],
        rulesCard: [
          { name: 'Livraria Serra Ltda', detail: 'Recebedor principal · agenda 30/60/90d', share: '88%', value: 'R$ 377,43' },
          { name: 'Plataforma Editorial', detail: 'Comissão marketplace · responde por disputa', share: '10%', value: 'R$ 42,89' },
          { name: 'Reserva técnica', detail: 'Retenção temporária de garantia', share: '2%', value: 'R$ 8,58' }
        ]
      },
      split2: {
        h3: 'Retentativa entre adquirentes sem cobrar duas vezes.',
        p1: 'Quando uma adquirente retorna erro de rede ou indisponibilidade temporária, a MergePay reenvia a autorização pelo conector secundário mantendo o mesmo token e a mesma referência do pedido.',
        p2: 'O histórico completo das tentativas, códigos ISO 8583 e tempos de resposta fica visível na consulta da transação para auditoria do seu time de engenharia.',
        panelTitle: 'Cascata de autorização · chg_01j9k7p9',
        panelKey: 'Idempotency-Key: idem_mooca_4019',
        attempts: [
          {
            provider: 'Tentativa 1 · Adquirente A',
            outcome: 'Timeout após 2.500 ms · fallback automático acionado',
            code: 'HTTP 504',
            dye: 'madder'
          },
          {
            provider: 'Tentativa 2 · Adquirente B',
            outcome: 'Autorizada e capturada · NSU 904218 · 480 ms',
            code: 'ISO 00',
            dye: 'verdigris'
          }
        ]
      },
      smalls: [
        {
          title: 'Chaves de idempotência nativas',
          body: 'Envie o cabeçalho Idempotency-Key em toda criação ou estorno. Retentativas de rede recebem a resposta original sem repetir a operação.'
        },
        {
          title: 'Estorno parcial no Pix e no cartão',
          body: 'Devolva parte de um pedido diretamente pela API. Os lançamentos de split acompanham o estorno proporcionalmente conforme a regra definida.'
        },
        {
          title: 'Conciliação por API e arquivo',
          body: 'Consulte o razão de partidas dobradas por período ou exporte o fechamento diário em CSV com identificador fim-a-fim do Pix e NSU de cartão.'
        },
        {
          title: 'Sandbox com cenários determinísticos',
          body: 'Simule aprovação, saldo insuficiente, timeout de adquirente, estorno e contestação usando valores e cartões de teste desde o primeiro minuto.'
        }
      ]
    },
    architecture: {
      h2: 'Cada centavo rastreável na sua infraestrutura.',
      p1: 'Os campos sensíveis de cartão nunca encostam no seu backend: o elemento hospedado da MergePay tokeniza o cartão direto no navegador e devolve apenas um identificador de uso controlado. No seu banco de dados ficam somente os IDs das cobranças, o razão de liquidação e os webhooks assinados.',
      p2: 'Todos os eventos seguem assinatura HMAC-SHA256 com carimbo de data para impedir replay. Se o seu endpoint ficar fora do ar, a fila reenvia com recuo exponencial e permite reprocessamento manual no console.',
      specs: [
        { term: 'Pix e Boleto', desc: 'QR Code dinâmico SPI, boleto híbrido registrado na CIP e devolução total ou parcial' },
        { term: 'Cartão', desc: 'Tokenização isolada PCI, 3DS 2.2 seletivo, captura em duas etapas e retentativa multi-adquirente' },
        { term: 'Webhooks', desc: 'Assinatura HMAC-SHA256 no cabeçalho MergePay-Signature com reenvio automático por 48 horas' }
      ],
      treeCaption:
        'Estrutura imutável de eventos e razão disponível por API. Sem SDK proprietário obrigatório para integrar.'
    },
    status: {
      h2: 'Onde estamos hoje.',
      lede: 'A MergePay opera em evolução contínua. Este é o estado real do que roda em produção e dos limites que você precisa conhecer antes de integrar.',
      cols: [
        {
          title: 'Em produção hoje',
          dye: 'verdigris',
          items: [
            'Pix cobrança imediata (QR dinâmico e copia e cola) com confirmação via webhook',
            'Cartão de crédito à vista e parcelado com captura automática ou em duas etapas',
            'Roteamento e retentativa entre duas ou mais adquirentes configuradas',
            'Boleto híbrido registrado na CIP com código de barras e QR Code Pix',
            'Split de pagamento em percentual ou valor fixo com saldo segregado',
            'Estorno total e parcial no Pix e no cartão de crédito',
            'Idempotência obrigatória em rotas de criação, captura e devolução',
            'Webhooks assinados com HMAC-SHA256 e log de entregas no console',
            'Extrato contábil exportável em JSON e CSV para conciliação bancária',
            'Ambiente sandbox determinístico com chaves de teste imediatas'
          ]
        },
        {
          title: 'Em homologação',
          dye: 'weld',
          items: [
            'Pix Automático para cobranças recorrentes com autorização prévia',
            'Antecipação programada de recebíveis de cartão via registradora'
          ]
        },
        {
          title: 'Bom saber',
          dye: 'madder',
          items: [
            'Ativação em produção exige CNPJ brasileiro ativo e validação societária (KYB)',
            'Processamento em produção opera apenas em Real brasileiro (BRL)',
            'Repasses bancários de boleto e cartão seguem o calendário de dias úteis da CIP',
            'Contestações de Pix via MED bloqueiam cautelarmente o valor até análise do banco participante',
            'Conectores diretos de adquirente adicional exigem credenciamento comercial prévio do lojista',
            'Webhooks não garantem ordenação estrita; use o campo sequence do evento para deduplicar'
          ]
        }
      ]
    },
    get: {
      h2: 'Sua próxima cobrança, conciliada.',
      lede: 'Crie uma conta de engenharia e gere chaves de sandbox agora.',
      cta: 'Criar conta no sandbox',
      meta: 'API REST v2 · JSON + HMAC-SHA256 · Chaves de teste imediatas',
      verifySummary: 'Verificar assinatura de webhook (exemplo)',
      verifySnippet:
        'openssl dgst -sha256 -hmac "$MERGEPAY_WEBHOOK_SECRET" \\\n  <<< "${TIMESTAMP}.${RAW_BODY}"\n# Compare em tempo constante com o valor v1= do cabeçalho MergePay-Signature',
      subNote: 'Taxas comerciais definidas conforme volume e mix de meios na ativação do CNPJ.',
      reqs: [
        { term: 'Cadastro', desc: 'E-mail corporativo para sandbox; CNPJ e conta bancária titular para produção' },
        { term: 'Integração', desc: 'Qualquer linguagem com cliente HTTPS/TLS 1.2+ e suporte a JSON' },
        { term: 'Segurança', desc: 'Cartão coletado via campos hospedados; seu servidor não manipula PAN nem CVV' },
        { term: 'Moeda', desc: 'Real brasileiro (BRL) para Pix, cartão nacional e boleto registrado' }
      ]
    },
    releases: {
      h2: 'Cada versão da API, registrada.',
      lede: 'Mudanças de contrato são versionadas por data e mantêm compatibilidade retroativa documentada.',
      stableLabel: 'Estável',
      notesSummary: 'Notas da versão',
      verifySummary: 'Verificar hash do schema OpenAPI',
      linkDocs: 'Ler referência da API',
      linkSchema: 'Baixar OpenAPI JSON',
      entries: [
        {
          version: 'API 2026-11-01',
          date: '1º de novembro de 2026',
          scope: 'Roteamento multi-adquirente e razão de split',
          hash: 'sha256:9f4b2c81d7e03a51b8c6e440219c7e2f8b04d1a9c5e3f2018a7d6c4b3e2f1a09',
          notes: [
            'Adicionado objeto routing_attempts na consulta de cobrança com código ISO e latência por tentativa.',
            'Split de estorno parcial agora aceita regra explícita por recebedor no payload de devolução.',
            'Cabeçalho MergePay-Signature passa a incluir versão v1 com tolerância recomendada de 300 segundos.'
          ]
        },
        {
          version: 'API 2026-09-15',
          date: '15 de setembro de 2026',
          scope: 'Boleto híbrido e filtros de conciliação',
          hash: 'sha256:4a1e8d03c92b7f60e12d5c89b34a67f012e9d8c7b6a543210fedcba987654321',
          notes: [
            'Emissão de boleto registrado na CIP com QR Code Pix vinculado ao mesmo identificador de cobrança.',
            'Exportação de extrato diário em CSV com coluna end_to_end_id para cruzamento direto no ERP.'
          ]
        },
        {
          version: 'API 2026-06-01',
          date: '1º de junho de 2026',
          scope: 'Base v2 · Pix SPI, Cartão e Idempotência',
          hash: 'sha256:7c2a19f0e84d6b53a2019c8e7f6d5b4a3c2e1f0d9b8a7c6e5d4f3a2b1c0d9e8f',
          notes: [
            'Unificação dos meios Pix e cartão de crédito sob o recurso /v2/charges.',
            'Obrigatoriedade do cabeçalho Idempotency-Key em todas as rotas de mutação financeira.'
          ]
        }
      ]
    },
    footer: {
      p1: 'MergePay é uma infraestrutura de gateway e orquestração de pagamentos desenhada para times de produto e engenharia financeira.',
      p2: 'Pix é marca registrada do Banco Central do Brasil. Bandeiras e nomes de adquirentes pertencem aos seus respectivos titulares.',
      links: [
        { label: 'Criar conta', href: '#start' },
        { label: 'Como funciona', href: '#how' },
        { label: 'Arquitetura', href: '#architecture' },
        { label: 'Versões da API', href: '#releases' }
      ]
    }
  },
  en: {
    meta: {
      title: 'MergePay: payment gateway and orchestrator for Brazilian software and commerce',
      description:
        'Process Pix, cards, and boleto through one REST API with multi-acquirer failover, recipient splits, and an auditable ledger.',
      skipLink: 'Skip to content'
    },
    nav: {
      how: 'How it works',
      architecture: 'Architecture',
      releases: 'Releases',
      cta: 'Create account',
      langLabel: 'Language',
      themeDark: 'Dark',
      themeLight: 'Light'
    },
    hero: {
      h1: 'Payments that reconcile to the cent.',
      lede: 'MergePay processes Pix, cards, and boleto in one REST API, routes retries across acquirers, and splits receivables before settlement.',
      primaryCta: 'Create account',
      secondaryCta: 'How it works',
      reqLead: 'Built for Brazilian legal entities (CNPJ).',
      reqRest: 'Sandbox keys issued on sign-up, with no activation fee.'
    },
    console: {
      windowTitle: 'MergePay · Settlement Console',
      envBadge: 'BR Production',
      filters: {
        all: 'All',
        pix: 'Pix',
        card: 'Card',
        boleto: 'Boleto'
      },
      railHealthTitle: 'Active rails',
      rails: [
        { name: 'SPI · Direct Pix', state: 'Online' },
        { name: 'Cards · 2 acquirers', state: 'Online' },
        { name: 'CIP · Hybrid boleto', state: 'Online' }
      ],
      queueTitle: 'Recent charges',
      splitHeading: 'Settlement split',
      webhookHeading: 'Delivered webhook',
      transactions: [
        {
          id: 'chg_01j9k8m2',
          merchant: 'Livraria Serra Ltda',
          method: 'pix',
          methodLabel: 'Dynamic Pix QR',
          amount: 'R$ 428.90',
          time: '14:02:11',
          status: 'Settled',
          acquirer: 'Direct SPI',
          idempotencyKey: 'idem_serra_88412',
          tracks: [
            { label: 'Gateway', dye: 'weld', startPct: 0, widthPct: 18, ms: '34 ms' },
            { label: 'SPI · Pix', dye: 'verdigris', startPct: 18, widthPct: 44, ms: '620 ms' },
            { label: 'Split', dye: 'woad', startPct: 62, widthPct: 16, ms: '28 ms' },
            { label: 'Webhook', dye: 'madder', startPct: 78, widthPct: 22, ms: '112 ms' }
          ],
          events: [
            { ts: '14:02:11.04', text: 'Charge created with key idem_serra_88412 and a 30-minute QR Code TTL.' },
            { ts: '14:02:11.69', text: 'Settlement confirmed on SPI with end-to-end ID E004169682026.' },
            { ts: '14:02:11.83', text: 'Split entries committed to the ledger and payment.settled delivered.' }
          ],
          splits: [
            { recipient: 'Livraria Serra', role: 'Primary recipient', amount: 'R$ 386.01' },
            { recipient: 'Editorial Platform', role: 'Marketplace fee', amount: 'R$ 42.89' }
          ],
          webhook: {
            event: 'payment.settled',
            httpStatus: '200 OK · 112 ms',
            signature: 't=1795701731,v1=8c4f19e2...a07b'
          }
        },
        {
          id: 'chg_01j9k7p9',
          merchant: 'Oficina Mooca Peças',
          method: 'card',
          methodLabel: 'Credit 3x · Visa',
          amount: 'R$ 1,290.00',
          time: '13:58:44',
          status: 'Captured',
          acquirer: 'Route B (retry)',
          idempotencyKey: 'idem_mooca_4019',
          tracks: [
            { label: 'Gateway', dye: 'weld', startPct: 0, widthPct: 12, ms: '29 ms' },
            { label: 'Route A', dye: 'madder', startPct: 12, widthPct: 24, ms: '502 timeout' },
            { label: 'Route B', dye: 'woad', startPct: 36, widthPct: 38, ms: '480 ms' },
            { label: 'Split', dye: 'verdigris', startPct: 74, widthPct: 26, ms: '41 ms' }
          ],
          events: [
            { ts: '13:58:44.11', text: 'Card tokenized in the PCI vault; first attempt sent to Acquirer A.' },
            { ts: '13:58:44.62', text: 'Acquirer A timed out; orchestrator failed over to Acquirer B without duplicating.' },
            { ts: '13:58:45.14', text: 'Capture confirmed (NSU 904218) and 3 installment receivables registered.' }
          ],
          splits: [
            { recipient: 'Oficina Mooca', role: 'Primary recipient', amount: 'R$ 1,135.20' },
            { recipient: 'Auto Catalog', role: 'Platform commission', amount: 'R$ 154.80' }
          ],
          webhook: {
            event: 'payment.captured',
            httpStatus: '200 OK · 94 ms',
            signature: 't=1795701525,v1=3e91ab04...f12c'
          }
        },
        {
          id: 'chg_01j9k6v3',
          merchant: 'Clínica Pinheiros',
          method: 'boleto',
          methodLabel: 'Hybrid boleto (Pix)',
          amount: 'R$ 760.00',
          time: '13:41:09',
          status: 'Registered',
          acquirer: 'CIP + Pix QR',
          idempotencyKey: 'idem_pinheiros_209',
          tracks: [
            { label: 'Gateway', dye: 'weld', startPct: 0, widthPct: 20, ms: '38 ms' },
            { label: 'CIP Registry', dye: 'woad', startPct: 20, widthPct: 45, ms: '310 ms' },
            { label: 'Pix QR', dye: 'verdigris', startPct: 65, widthPct: 20, ms: '85 ms' },
            { label: 'Webhook', dye: 'madder', startPct: 85, widthPct: 15, ms: '78 ms' }
          ],
          events: [
            { ts: '13:41:09.02', text: 'Slip registered on CIP with both barcode and Pix QR Code on one document.' },
            { ts: '13:41:09.41', text: 'Digitable line and PDF generated for delivery by the clinic billing system.' }
          ],
          splits: [
            { recipient: 'Clínica Pinheiros', role: 'Full settlement', amount: 'R$ 760.00' }
          ],
          webhook: {
            event: 'boleto.registered',
            httpStatus: '200 OK · 78 ms',
            signature: 't=1795700469,v1=51d0c8b7...94ae'
          }
        }
      ]
    },
    railsSplit: {
      h2: 'Two rails, no hosted redirect.',
      lede: 'MergePay runs checkout inside your own domain. Direct Pix and multi-acquirer cards travel on separate rails, so buyers never leave your application.',
      channel1Title: 'Direct Pix',
      channel1Sub: 'SPI settlement',
      channel2Title: 'Card rail',
      channel2Sub: 'Multi-acquirer',
      note: 'Card numbers move straight from the browser to the token vault, never touching your server.'
    },
    how: {
      h2: 'From checkout request to settled payout.',
      lede: 'You send one signed request with an idempotency key. MergePay handles routing, recipient splits, and the final ledger event.',
      steps: [
        {
          num: 1,
          dye: 'madder',
          title: 'Charge',
          body: 'Create Pix, card, or hybrid boleto charges on the same REST endpoint. The idempotency key guarantees client retries never create duplicate charges.'
        },
        {
          num: 2,
          dye: 'weld',
          title: 'Route',
          body: 'For card transactions, rules by card brand, installments, or gateway timeout fail over to a secondary acquirer inside the same synchronous call.'
        },
        {
          num: 3,
          dye: 'woad',
          title: 'Verify',
          body: 'Fraud scoring and selective 3DS 2.2 challenges trigger based on transaction risk, keeping low-risk recurring charges moving without extra friction.'
        },
        {
          num: 4,
          dye: 'verdigris',
          title: 'Split',
          body: 'Attach percentage or fixed-amount split rules at charge creation or capture. Each recipient keeps a segregated balance in the ledger.'
        },
        {
          num: 5,
          dye: 'madder',
          title: 'Reconcile',
          body: 'Every state change dispatches an HMAC-SHA256 signed webhook and updates the settlement statement available via API or CSV export.'
        }
      ]
    },
    features: {
      split1: {
        h3: 'Payment splits without end-of-month spreadsheets.',
        p1: 'Marketplaces and SaaS platforms declare recipient splits directly in the charge payload. MergePay resolves rounding cents and posts each share to segregated sub-accounts.',
        p2: 'You define who absorbs processing fees and who bears chargeback liability before funds settle.',
        panelTitle: 'Split rule · Order #88412',
        panelMeta: 'Total R$ 428.90',
        modePix: 'Pix (D+0)',
        modeCard: 'Card (3x)',
        rulesPix: [
          { name: 'Livraria Serra Ltda', detail: 'Primary recipient · immediate settlement', share: '90%', value: 'R$ 386.01' },
          { name: 'Editorial Platform', detail: 'Marketplace fee · absorbs rail fee', share: '10%', value: 'R$ 42.89' }
        ],
        rulesCard: [
          { name: 'Livraria Serra Ltda', detail: 'Primary recipient · 30/60/90d schedule', share: '88%', value: 'R$ 377.43' },
          { name: 'Editorial Platform', detail: 'Marketplace fee · dispute liability', share: '10%', value: 'R$ 42.89' },
          { name: 'Rolling reserve', detail: 'Temporary risk hold', share: '2%', value: 'R$ 8.58' }
        ]
      },
      split2: {
        h3: 'Acquirer failover without charging twice.',
        p1: 'When a primary acquirer returns a network timeout or temporary outage, MergePay replays authorization on the backup connector using the same token and order reference.',
        p2: 'Every attempt, ISO 8583 response code, and elapsed latency stays attached to the charge record for engineering audits.',
        panelTitle: 'Authorization cascade · chg_01j9k7p9',
        panelKey: 'Idempotency-Key: idem_mooca_4019',
        attempts: [
          {
            provider: 'Attempt 1 · Acquirer A',
            outcome: 'Timed out after 2,500 ms · automatic failover triggered',
            code: 'HTTP 504',
            dye: 'madder'
          },
          {
            provider: 'Attempt 2 · Acquirer B',
            outcome: 'Authorized and captured · NSU 904218 · 480 ms',
            code: 'ISO 00',
            dye: 'verdigris'
          }
        ]
      },
      smalls: [
        {
          title: 'Native idempotency keys',
          body: 'Pass the Idempotency-Key header on every charge or refund. Network retries return the original result without repeating the mutation.'
        },
        {
          title: 'Partial refunds on Pix and cards',
          body: 'Refund part of an order through the API. Split ledger postings reverse proportionally according to the configured liability rule.'
        },
        {
          title: 'API and CSV reconciliation',
          body: 'Query the double-entry ledger by date range or export daily settlement files containing Pix end-to-end IDs and card NSU codes.'
        },
        {
          title: 'Deterministic sandbox scenarios',
          body: 'Trigger approvals, insufficient funds, acquirer timeouts, refunds, and disputes using test amounts and test cards from day one.'
        }
      ]
    },
    architecture: {
      h2: 'Every cent traceable inside your own stack.',
      p1: 'Raw card data never reaches your backend: MergePay hosted fields tokenize the card in the browser and return a scoped token. Your database stores only charge IDs, double-entry ledger lines, and signed webhook deliveries.',
      p2: 'All webhook payloads carry an HMAC-SHA256 signature with a timestamp to prevent replay. When your endpoint is down, delivery retries with exponential backoff and supports manual replay in the console.',
      specs: [
        { term: 'Pix and Boleto', desc: 'Dynamic SPI QR Codes, CIP-registered hybrid boleto, and full or partial refunds' },
        { term: 'Cards', desc: 'Isolated PCI vaulting, selective 3DS 2.2, two-step capture, and multi-acquirer retries' },
        { term: 'Webhooks', desc: 'HMAC-SHA256 verification via MergePay-Signature header with 48-hour automatic retries' }
      ],
      treeCaption:
        'Immutable event and ledger records over plain HTTPS JSON. No proprietary SDK required to integrate.'
    },
    status: {
      h2: 'Where it stands.',
      lede: 'MergePay is in active development. This is what runs in production today and the operational limits worth knowing upfront.',
      cols: [
        {
          title: 'Works now',
          dye: 'verdigris',
          items: [
            'Immediate Pix charges (dynamic QR and copy-paste) with webhook confirmation',
            'Credit card single and installment charges with automatic or two-step capture',
            'Multi-acquirer routing and automatic failover across configured connectors',
            'CIP-registered hybrid boleto combining barcode and Pix QR Code',
            'Percentage and fixed-amount payment splits with segregated balances',
            'Full and partial refunds on Pix and credit card charges',
            'Required idempotency keys across charge, capture, and refund endpoints',
            'HMAC-SHA256 signed webhooks with full delivery logs in the console',
            'Exportable double-entry ledger in JSON and CSV for bank reconciliation',
            'Deterministic sandbox environment with immediate test keys'
          ]
        },
        {
          title: 'On the way',
          dye: 'weld',
          items: [
            'Pix Automático for recurring charges with pre-authorized mandates',
            'Scheduled card receivable anticipation via Brazilian registry chambers'
          ]
        },
        {
          title: 'Good to know',
          dye: 'madder',
          items: [
            'Production activation requires an active Brazilian CNPJ and KYB review',
            'Production settlement currently supports Brazilian Real (BRL) only',
            'Boleto and card bank payouts follow the Brazilian CIP business-day calendar',
            'Pix MED dispute claims place a precautionary hold until bank resolution',
            'Direct secondary acquirer connectors require an existing merchant affiliation',
            'Webhooks are not strictly ordered; deduplicate using the event sequence field'
          ]
        }
      ]
    },
    get: {
      h2: 'Your next charge, reconciled.',
      lede: 'Create an engineering account and generate sandbox keys right away.',
      cta: 'Create sandbox account',
      meta: 'REST API v2 · JSON + HMAC-SHA256 · Immediate test keys',
      verifySummary: 'Verify webhook signature (example)',
      verifySnippet:
        'openssl dgst -sha256 -hmac "$MERGEPAY_WEBHOOK_SECRET" \\\n  <<< "${TIMESTAMP}.${RAW_BODY}"\n# Constant-time compare against v1= in the MergePay-Signature header',
      subNote: 'Commercial pricing is set by volume and payment mix during CNPJ onboarding.',
      reqs: [
        { term: 'Account', desc: 'Work email for sandbox; Brazilian CNPJ and matching bank account for production' },
        { term: 'Integration', desc: 'Any runtime with an HTTPS/TLS 1.2+ client and JSON parser' },
        { term: 'Security', desc: 'Cards collected via hosted fields; your servers never handle PAN or CVV' },
        { term: 'Currency', desc: 'Brazilian Real (BRL) for Pix, domestic cards, and registered boleto' }
      ]
    },
    releases: {
      h2: 'Every API version, in view.',
      lede: 'Contract changes are date-versioned with documented backwards compatibility.',
      stableLabel: 'Stable',
      notesSummary: 'Release notes',
      verifySummary: 'Verify OpenAPI schema hash',
      linkDocs: 'Read API reference',
      linkSchema: 'Download OpenAPI JSON',
      entries: [
        {
          version: 'API 2026-11-01',
          date: 'Nov 1, 2026',
          scope: 'Multi-acquirer routing and split ledger',
          hash: 'sha256:9f4b2c81d7e03a51b8c6e440219c7e2f8b04d1a9c5e3f2018a7d6c4b3e2f1a09',
          notes: [
            'Added routing_attempts array to charge responses with per-attempt ISO codes and latency.',
            'Partial refund splits now accept explicit per-recipient reversal rules in the refund payload.',
            'MergePay-Signature header adds v1 versioning with a recommended 300-second replay window.'
          ]
        },
        {
          version: 'API 2026-09-15',
          date: 'Sep 15, 2026',
          scope: 'Hybrid boleto and reconciliation exports',
          hash: 'sha256:4a1e8d03c92b7f60e12d5c89b34a67f012e9d8c7b6a543210fedcba987654321',
          notes: [
            'CIP-registered boleto now includes a linked Pix QR Code under the same charge ID.',
            'Daily CSV settlement export includes end_to_end_id for direct ERP matching.'
          ]
        },
        {
          version: 'API 2026-06-01',
          date: 'Jun 1, 2026',
          scope: 'v2 Foundation · Pix SPI, Cards, and Idempotency',
          hash: 'sha256:7c2a19f0e84d6b53a2019c8e7f6d5b4a3c2e1f0d9b8a7c6e5d4f3a2b1c0d9e8f',
          notes: [
            'Unified Pix and credit card creation under /v2/charges.',
            'Idempotency-Key header enforced across all financial mutation endpoints.'
          ]
        }
      ]
    },
    footer: {
      p1: 'MergePay is a payment gateway and orchestration infrastructure built for product and financial engineering teams.',
      p2: 'Pix is a registered trademark of Banco Central do Brasil. Card network and acquirer names belong to their respective owners.',
      links: [
        { label: 'Create account', href: '#start' },
        { label: 'How it works', href: '#how' },
        { label: 'Architecture', href: '#architecture' },
        { label: 'API versions', href: '#releases' }
      ]
    }
  }
};
