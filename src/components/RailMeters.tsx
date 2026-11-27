import { useMemo, type CSSProperties } from 'react';
import type { PageCopy } from '../content/copy';

interface RailMetersProps {
  copy: PageCopy['railsSplit'];
}

function generateDeterministicBars(initialSeed: number, count = 48): number[] {
  let seed = initialSeed;
  const bars: number[] = [];
  for (let i = 0; i < count; i += 1) {
    seed = (seed * 9301 + 49297) % 233280;
    const rand = seed / 233280;
    const active = Math.sin(i / 4 + initialSeed) > -0.2;
    const height = active ? 30 + rand * 70 : 6 + rand * 10;
    bars.push(Math.round(height));
  }
  return bars;
}

export function RailMeters({ copy }: RailMetersProps) {
  const pixBars = useMemo(() => generateDeterministicBars(19, 48), []);
  const cardBars = useMemo(() => generateDeterministicBars(73, 48), []);

  return (
    <div className="channels">
      <div className="channel-row">
        <div className="channel-label">
          <strong>{copy.channel1Title}</strong>
          <span>{copy.channel1Sub}</span>
        </div>
        <div
          className="meter"
          role="img"
          aria-label={`${copy.channel1Title}: ${copy.channel1Sub}`}
          style={{ '--dye': 'var(--verdigris)' } as CSSProperties}
        >
          {pixBars.map((h, idx) => (
            <span
              key={idx}
              className="meter__bar"
              style={{ height: `${h}%`, opacity: h > 20 ? 0.92 : 0.4 }}
            />
          ))}
        </div>
      </div>

      <div className="channel-row">
        <div className="channel-label">
          <strong>{copy.channel2Title}</strong>
          <span>{copy.channel2Sub}</span>
        </div>
        <div
          className="meter"
          role="img"
          aria-label={`${copy.channel2Title}: ${copy.channel2Sub}`}
          style={{ '--dye': 'var(--woad)' } as CSSProperties}
        >
          {cardBars.map((h, idx) => (
            <span
              key={idx}
              className="meter__bar"
              style={{ height: `${h}%`, opacity: h > 20 ? 0.92 : 0.4 }}
            />
          ))}
        </div>
      </div>

      <p className="channels__note">{copy.note}</p>
    </div>
  );
}
