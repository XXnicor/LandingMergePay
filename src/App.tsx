import { useEffect, useRef, useState, type CSSProperties } from 'react';
import { BrandMark } from './components/BrandMark';
import { RetryCascadePanel, SplitRulePanel } from './components/FeaturePanels';
import { GatewayConsole } from './components/GatewayConsole';
import { RailMeters } from './components/RailMeters';
import { COPY, type Locale } from './content/copy';

type Theme = 'dark' | 'light';

const DYE_MAP = {
  madder: 'var(--madder)',
  weld: 'var(--weld)',
  woad: 'var(--woad)',
  verdigris: 'var(--verdigris)'
} as const;

export function App() {
  const [locale, setLocale] = useState<Locale>('pt-BR');
  const [theme, setTheme] = useState<Theme>('dark');
  const langDetailsRef = useRef<HTMLDetailsElement>(null);

  const t = COPY[locale];

  useEffect(() => {
    document.documentElement.lang = locale;
    document.title = t.meta.title;
    const desc = document.querySelector('meta[name="description"]');
    if (desc) desc.setAttribute('content', t.meta.description);
  }, [locale, t.meta.description, t.meta.title]);

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    const themeMeta = document.querySelector('meta[name="theme-color"]');
    if (themeMeta) {
      themeMeta.setAttribute('content', theme === 'dark' ? '#161618' : '#ffffff');
    }
  }, [theme]);

  const handleLocaleChange = (next: Locale) => {
    setLocale(next);
    if (langDetailsRef.current) {
      langDetailsRef.current.open = false;
    }
  };

  return (
    <>
      <header className="site-header">
        <div className="wrap site-header__inner">
          <a className="skip-link" href="#top">
            {t.meta.skipLink}
          </a>

          <a className="brand-lockup" href="#top">
            <BrandMark />
            <span>MergePay</span>
          </a>

          <nav className="site-nav" aria-label="Navegação principal">
            <div className="nav-links">
              <a className="nav-link" href="#how">
                {t.nav.how}
              </a>
              <a className="nav-link" href="#architecture">
                {t.nav.architecture}
              </a>
              <a className="nav-link" href="#releases">
                {t.nav.releases}
              </a>
            </div>

            <div className="nav-controls">
              <details className="lang-menu" ref={langDetailsRef}>
                <summary className="icon-trigger" aria-label={t.nav.langLabel}>
                  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" aria-hidden="true">
                    <circle cx="12" cy="12" r="9.5" />
                    <path d="M2.5 12h19M12 2.5c2.6 2.8 4 6.1 4 9.5s-1.4 6.7-4 9.5c-2.6-2.8-4-6.1-4-9.5s1.4-6.7 4-9.5Z" />
                  </svg>
                  <span>{locale === 'pt-BR' ? 'PT' : 'EN'}</span>
                </summary>
                <div className="lang-menu__list">
                  <button
                    type="button"
                    className="lang-menu__option"
                    aria-current={locale === 'pt-BR' ? 'true' : undefined}
                    onClick={() => handleLocaleChange('pt-BR')}
                  >
                    <span>Português (Brasil)</span>
                  </button>
                  <button
                    type="button"
                    className="lang-menu__option"
                    aria-current={locale === 'en' ? 'true' : undefined}
                    onClick={() => handleLocaleChange('en')}
                  >
                    <span>English</span>
                  </button>
                </div>
              </details>

              <button
                type="button"
                className="icon-trigger"
                aria-label={theme === 'dark' ? t.nav.themeLight : t.nav.themeDark}
                onClick={() => setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'))}
              >
                {theme === 'dark' ? t.nav.themeLight : t.nav.themeDark}
              </button>

              <a className="btn btn--sm" href="#start">
                {t.nav.cta}
              </a>
            </div>
          </nav>
        </div>
      </header>

      <main id="top">
        {/* Section 1: Editorial Hero + Live Gateway Console */}
        <section className="hero" data-enter aria-labelledby="hero-heading">
          <div className="wrap">
            <div className="hero__copy">
              <h1 id="hero-heading" className="hero-title">
                {t.hero.h1}
              </h1>
              <p className="hero-lede">{t.hero.lede}</p>
              <div className="hero__actions">
                <a className="btn" href="#start">
                  {t.hero.primaryCta}
                </a>
                <a className="btn btn--quiet" href="#how">
                  {t.hero.secondaryCta}
                </a>
              </div>
              <p className="hero__req">
                <strong>{t.hero.reqLead}</strong> {t.hero.reqRest}
              </p>
            </div>

            <div className="hero__window-wrap">
              <GatewayConsole copy={t.console} />
            </div>
          </div>
        </section>

        {/* Section 2: Dual Rail Split + Deterministic Meters */}
        <section className="band" aria-labelledby="rails-heading">
          <div className="wrap rail-split">
            <div>
              <h2 id="rails-heading" className="h2">
                {t.railsSplit.h2}
              </h2>
              <p className="lede">{t.railsSplit.lede}</p>
            </div>
            <RailMeters copy={t.railsSplit} />
          </div>
        </section>

        {/* Section 3: 5-Step Vertical Warp Timeline */}
        <section id="how" className="band band--tight" aria-labelledby="how-heading">
          <div className="wrap">
            <div className="steps-header">
              <h2 id="how-heading" className="h2">
                {t.how.h2}
              </h2>
              <p className="lede">{t.how.lede}</p>
            </div>

            <ol className="steps">
              {t.how.steps.map((step) => (
                <li
                  key={step.num}
                  className="step"
                  style={{ '--dye': DYE_MAP[step.dye] } as CSSProperties}
                >
                  <span className="step__num" aria-hidden="true">
                    {step.num}
                  </span>
                  <h3 className="step__title">{step.title}</h3>
                  <p className="step__body">{step.body}</p>
                </li>
              ))}
            </ol>
          </div>
        </section>

        {/* Section 4: Alternating Feature Splits + 2x2 Capabilities */}
        <section className="band band--tight" aria-label="Recursos de roteamento e split">
          <div className="wrap">
            <div className="feature">
              <div className="feature__copy">
                <h3 className="h3-feature">{t.features.split1.h3}</h3>
                <p>{t.features.split1.p1}</p>
                <p>{t.features.split1.p2}</p>
              </div>
              <div className="feature__panel">
                <SplitRulePanel copy={t.features.split1} />
              </div>
            </div>

            <div className="feature feature--flip">
              <div className="feature__copy">
                <h3 className="h3-feature">{t.features.split2.h3}</h3>
                <p>{t.features.split2.p1}</p>
                <p>{t.features.split2.p2}</p>
              </div>
              <div className="feature__panel">
                <RetryCascadePanel copy={t.features.split2} />
              </div>
            </div>

            <div className="smalls">
              {t.features.smalls.map((item) => (
                <div key={item.title} className="smalls__item">
                  <h4>{item.title}</h4>
                  <p>{item.body}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Section 5: Full-Bleed Dark-Teal Architecture & Ledger Band (.loom) */}
        <section id="architecture" className="band loom" aria-labelledby="arch-heading">
          <div className="wrap loom__grid">
            <div className="loom__prose">
              <h2 id="arch-heading" className="h2">
                {t.architecture.h2}
              </h2>
              <p>{t.architecture.p1}</p>
              <p className="loom__note">{t.architecture.p2}</p>

              <dl className="specs-dl">
                {t.architecture.specs.map((spec) => (
                  <div key={spec.term} className="specs-dl__row">
                    <dt>{spec.term}</dt>
                    <dd>{spec.desc}</dd>
                  </div>
                ))}
              </dl>
            </div>

            <div>
              <div className="tree-card">
                <pre>
                  <code>
                    <span className="hl">POST /v2/charges</span>
                    {'\n'}  Idempotency-Key: <span className="dim">idem_serra_88412</span>
                    {'\n'}  MergePay-Version: <span className="dim">2026-11-01</span>
                    {'\n\n'}ledger/2026-11-27/
                    {'\n'}  chg_01j9k8m2/
                    {'\n'}    charge.json        <span className="dim">method, amount, end_to_end_id</span>
                    {'\n'}    routing.json       <span className="dim">acquirer attempts, ISO codes</span>
                    {'\n'}    splits.json        <span className="dim">recipients, rounding, liability</span>
                    {'\n'}    postings/          <span className="dim">double-entry debit &amp; credit</span>
                    {'\n'}  webhooks/
                    {'\n'}    evt_01j9k8m9.json  <span className="dim">HMAC-SHA256 · HTTP 200</span>
                  </code>
                </pre>
              </div>
              <p className="loom__caption">{t.architecture.treeCaption}</p>
            </div>
          </div>
        </section>

        {/* Section 6: 3-Column Status Matrix */}
        <section id="status" className="band" aria-labelledby="status-heading">
          <div className="wrap">
            <h2 id="status-heading" className="h2">
              {t.status.h2}
            </h2>
            <p className="lede">{t.status.lede}</p>

            <div className="status-grid">
              {t.status.cols.map((col) => (
                <div
                  key={col.title}
                  className="status-col"
                  style={{ '--dye': DYE_MAP[col.dye] } as CSSProperties}
                >
                  <h3>{col.title}</h3>
                  <ul>
                    {col.items.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Section 7: Centered Sandbox Onboarding CTA */}
        <section id="start" className="band band--tight get-band" aria-labelledby="get-heading">
          <div className="wrap get-stack">
            <BrandMark className="get-icon" />
            <h2 id="get-heading" className="h2">
              {t.get.h2}
            </h2>
            <p className="lede">{t.get.lede}</p>
            <a className="btn btn--lg" href="mailto:engenharia@mergepay.example?subject=Sandbox%20MergePay">
              {t.get.cta}
            </a>
            <p className="get-meta">{t.get.meta}</p>

            <details className="verify-details">
              <summary>{t.get.verifySummary}</summary>
              <div className="verify-details__box">
                <pre style={{ margin: 0 }}>{t.get.verifySnippet}</pre>
              </div>
            </details>

            <p className="get-meta">{t.get.subNote}</p>

            <dl className="reqs-dl">
              {t.get.reqs.map((req) => (
                <div key={req.term} style={{ display: 'contents' }}>
                  <dt>{req.term}</dt>
                  <dd>{req.desc}</dd>
                </div>
              ))}
            </dl>
          </div>
        </section>

        {/* Section 8: API Release History */}
        <section id="releases" className="band releases-band" aria-labelledby="releases-heading">
          <div className="wrap">
            <h2 id="releases-heading" className="h2">
              {t.releases.h2}
            </h2>
            <p className="lede">{t.releases.lede}</p>

            <div className="release-list">
              {t.releases.entries.map((entry) => (
                <article key={entry.version} className="release-entry">
                  <div className="release-heading">
                    <h3>{entry.version}</h3>
                    <span className="badge-stable">{t.releases.stableLabel}</span>
                  </div>
                  <p className="release-meta">
                    {entry.date} · {entry.scope}
                  </p>

                  <details className="release-notes">
                    <summary>{t.releases.notesSummary}</summary>
                    <ul>
                      {entry.notes.map((note) => (
                        <li key={note}>{note}</li>
                      ))}
                    </ul>
                  </details>

                  <div className="release-links">
                    <a className="text-link" href="#architecture">
                      {t.releases.linkDocs}
                    </a>
                    <a className="text-link" href="#start">
                      {t.releases.linkSchema}
                    </a>
                  </div>

                  <details className="release-notes" style={{ marginTop: 10, marginBottom: 0 }}>
                    <summary style={{ fontSize: 13.5, color: 'var(--ink-3)', fontWeight: 400 }}>
                      {t.releases.verifySummary}
                    </summary>
                    <div className="release-hash">{entry.hash}</div>
                  </details>
                </article>
              ))}
            </div>
          </div>
        </section>
      </main>

      <footer className="foot">
        <div className="wrap foot__grid">
          <div className="foot__prose">
            <p>{t.footer.p1}</p>
            <p>{t.footer.p2}</p>
          </div>

          <nav className="foot__links" aria-label="Links do rodapé">
            {t.footer.links.map((link) => (
              <a key={link.label} href={link.href}>
                {link.label}
              </a>
            ))}
          </nav>

          <div className="foot__langs" aria-label={t.nav.langLabel}>
            <button
              type="button"
              className="lang-btn"
              aria-current={locale === 'pt-BR' ? 'true' : undefined}
              onClick={() => handleLocaleChange('pt-BR')}
            >
              Português (Brasil)
            </button>
            <button
              type="button"
              className="lang-btn"
              aria-current={locale === 'en' ? 'true' : undefined}
              onClick={() => handleLocaleChange('en')}
            >
              English
            </button>
          </div>
        </div>
      </footer>
    </>
  );
}

export default App;
