import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { AppIcon } from './Icon';

describe('AppIcon', () => {
  it('renders a known Lucide icon with standardized size', () => {
    const { container } = render(<AppIcon name="Atom" size="lg" aria-label="Science" />);
    const svg = container.querySelector('svg');
    expect(svg).toBeInTheDocument();
    expect(svg).toHaveAttribute('width', '24');
    expect(svg).toHaveAttribute('height', '24');
  });

  it('falls back gracefully when given an unknown icon name', () => {
    const { container } = render(<AppIcon name="NonExistentIcon" aria-label="Fallback" />);
    const svg = container.querySelector('svg');
    expect(svg).toBeInTheDocument();
  });
});
