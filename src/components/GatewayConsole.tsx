import { useState, type CSSProperties } from 'react';
import type { PageCopy } from '../content/copy';

interface GatewayConsoleProps {
  copy: PageCopy['console'];
}

type FilterMethod = 'all' | 'pix' | 'card' | 'boleto';

const DYE_VAR: Record<'verdigris' | 'woad' | 'weld' | 'madder', string> = {
  verdigris: 'var(--verdigris)',
  woad: 'var(--woad)',
  weld: 'var(--weld)',
  madder: 'var(--madder)'
};

export function GatewayConsole({ copy }: GatewayConsoleProps) {
  const [filter, setFilter] = useState<FilterMethod>('all');
  const [selectedId, setSelectedId] = useState<string>(copy.transactions[0].id);

  const visible =
    filter === 'all'
      ? copy.transactions
      : copy.transactions.filter((tx) => tx.method === filter);

  const active = visible.find((tx) => tx.id === selectedId) ?? visible[0] ?? copy.transactions[0];

  return (
    <div className="gateway-window" role="region" aria-label={copy.windowTitle}>
      <div className="gateway-window__topbar">
        <div className="window-dots" aria-hidden="true">
          <span />
          <span />
          <span />
        </div>
        <span className="window-title">{copy.windowTitle}</span>
        <span className="window-env">
          <span className="window-env__dot" aria-hidden="true" />
          {copy.envBadge}
        </span>
      </div>

      <div className="gateway-window__body">
        <aside className="gw-sidebar" aria-label="Filtros de trilha">
          <div className="gw-nav-list">
            {(['all', 'pix', 'card', 'boleto'] as const).map((key) => {
              const count =
                key === 'all'
                  ? copy.transactions.length
                  : copy.transactions.filter((tx) => tx.method === key).length;
              return (
                <button
                  key={key}
                  type="button"
                  className="gw-nav-btn"
                  aria-pressed={filter === key}
                  onClick={() => {
                    setFilter(key);
                    const next =
                      key === 'all'
                        ? copy.transactions[0]
                        : copy.transactions.find((tx) => tx.method === key);
                    if (next) setSelectedId(next.id);
                  }}
                >
                  <span>{copy.filters[key]}</span>
                  <span>{count}</span>
                </button>
              );
            })}
          </div>

          <div className="gw-rails-status">
            <span>{copy.railHealthTitle}</span>
            {copy.rails.map((rail) => (
              <div key={rail.name} className="gw-rail-dot">
                <i aria-hidden="true" />
                <span>{rail.name}</span>
              </div>
            ))}
          </div>
        </aside>

        <div className="gw-list" role="listbox" aria-label={copy.queueTitle}>
          <div className="gw-list__head">{copy.queueTitle}</div>
          {visible.map((tx) => (
            <button
              key={tx.id}
              type="button"
              role="option"
              className="gw-tx-item"
              aria-selected={tx.id === active.id}
              onClick={() => setSelectedId(tx.id)}
            >
              <div className="gw-tx-item__top">
                <span>{tx.merchant}</span>
                <span className="gw-tx-item__amount">{tx.amount}</span>
              </div>
              <div className="gw-tx-item__sub">
                <span>{tx.methodLabel}</span>
                <span className="gw-pill">{tx.status}</span>
              </div>
            </button>
          ))}
        </div>

        <div className="gw-detail">
          <div>
            <h3 className="gw-detail__title">{active.merchant}</h3>
            <p className="gw-detail__meta">
              {active.id} · {active.amount} · {active.acquirer} · {active.time}
            </p>
          </div>

          <div className="gw-weave">
            {active.tracks.map((track) => (
              <div
                key={track.label}
                className="gw-weave__row"
                style={{ '--dye': DYE_VAR[track.dye] } as CSSProperties}
              >
                <span className="gw-weave__label">
                  <i aria-hidden="true" />
                  {track.label}
                </span>
                <div className="gw-weave__track" aria-hidden="true">
                  <div
                    className="gw-weave__seg"
                    style={{ left: `${track.startPct}%`, width: `${track.widthPct}%` }}
                  />
                </div>
                <span className="gw-weave__time">{track.ms}</span>
              </div>
            ))}
          </div>

          <div className="gw-events">
            {active.events.map((ev) => (
              <div key={ev.ts} className="gw-event">
                <span className="gw-event__ts">{ev.ts}</span>
                <span className="gw-event__text">{ev.text}</span>
              </div>
            ))}
          </div>
        </div>

        <aside className="gw-summary">
          <div className="gw-summary__block">
            <h4>{copy.splitHeading}</h4>
            <div className="gw-split-list">
              {active.splits.map((s) => (
                <div key={s.recipient} className="gw-split-row">
                  <div>
                    <div>{s.recipient}</div>
                    <div style={{ fontSize: 11.5, color: 'var(--ink-3)' }}>{s.role}</div>
                  </div>
                  <code>{s.amount}</code>
                </div>
              ))}
            </div>
          </div>

          <div className="gw-summary__block">
            <h4>{copy.webhookHeading}</h4>
            <div className="gw-webhook-box">
              <div>{active.webhook.event}</div>
              <div style={{ color: 'var(--verdigris)' }}>{active.webhook.httpStatus}</div>
              <div style={{ color: 'var(--ink-3)', marginTop: 4 }}>{active.webhook.signature}</div>
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}
