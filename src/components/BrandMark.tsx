import type { SVGProps } from 'react';

export function BrandMark(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" aria-hidden="true" {...props}>
      <rect width="64" height="64" rx="15" fill="var(--loom)" />
      <rect x="12" y="17" width="16" height="5" rx="2.5" fill="var(--weld)" />
      <rect x="32" y="17" width="20" height="5" rx="2.5" fill="var(--verdigris)" />
      <rect x="12" y="29.5" width="40" height="5" rx="2.5" fill="#eef4f2" />
      <rect x="12" y="42" width="22" height="5" rx="2.5" fill="var(--madder)" />
      <rect x="38" y="42" width="14" height="5" rx="2.5" fill="var(--woad)" />
    </svg>
  );
}
