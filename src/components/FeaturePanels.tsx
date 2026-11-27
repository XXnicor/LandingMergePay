import { useState } from 'react';
import type { PageCopy } from '../content/copy';

export function SplitRulePanel({ copy }: { copy: PageCopy['features']['split1'] }) {
  const [mode, setMode] = useState<'pix' | 'card'>('pix');
  const rules = mode === 'pix' ? copy.rulesPix : copy.rulesCard;

  return (
    <div className="panel">
      <div className="ui-crop">
        <div className="ui-crop__head">
          <div>
            <div className="ui-crop__title">{copy.panelTitle}</div>
            <div className="ui-crop__mono">{copy.panelMeta}</div>
          </div>
          <div style={{ display: 'flex', gap: 6 }}>
            <button
              type="button"
              className="icon-trigger"
              aria-pressed={mode === 'pix'}
              style={
                mode === 'pix'
                  ? { background: 'var(--sel)', color: 'var(--verdigris)', borderColor: 'transparent' }
                  : undefined
              }
              onClick={() => setMode('pix')}
            >
              {copy.modePix}
            </button>
            <button
              type="button"
              className="icon-trigger"
              aria-pressed={mode === 'card'}
              style={
                mode === 'card'
                  ? { background: 'var(--sel)', color: 'var(--verdigris)', borderColor: 'transparent' }
                  : undefined
              }
              onClick={() => setMode('card')}
            >
              {copy.modeCard}
            </button>
          </div>
        </div>

        {rules.map((rule) => (
          <div key={rule.name} className="split-rule-row">
            <div>
              <strong>{rule.name}</strong>
              <span>{rule.detail}</span>
            </div>
            <span className="split-rule-share">{rule.share}</span>
            <span className="split-rule-val">{rule.value}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export function RetryCascadePanel({ copy }: { copy: PageCopy['features']['split2'] }) {
  return (
    <div className="panel">
      <div className="ui-crop">
        <div className="ui-crop__head">
          <div>
            <div className="ui-crop__title">{copy.panelTitle}</div>
            <div className="ui-crop__mono">{copy.panelKey}</div>
          </div>
        </div>

        {copy.attempts.map((attempt) => (
          <div key={attempt.provider} className="cascade-step">
            <div className="cascade-step__top">
              <span style={{ color: 'var(--ink)' }}>{attempt.provider}</span>
              <span
                style={{
                  fontFamily: 'var(--font-mono)',
                  fontSize: 12,
                  color: attempt.dye === 'verdigris' ? 'var(--verdigris)' : 'var(--madder)'
                }}
              >
                {attempt.code}
              </span>
            </div>
            <div className="cascade-step__meta">{attempt.outcome}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
