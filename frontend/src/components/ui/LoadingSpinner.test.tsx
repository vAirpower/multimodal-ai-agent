import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import LoadingSpinner from './LoadingSpinner';

describe('LoadingSpinner Component', () => {
  it('renders loading spinner', () => {
    render(<LoadingSpinner />);
    expect(screen.getByRole('status')).toBeInTheDocument();
  });

  it('renders with different sizes', () => {
    const { rerender } = render(<LoadingSpinner size="sm" />);
    expect(screen.getByRole('status').querySelector('svg')).toHaveClass('w-4', 'h-4');

    rerender(<LoadingSpinner size="md" />);
    expect(screen.getByRole('status').querySelector('svg')).toHaveClass('w-8', 'h-8');

    rerender(<LoadingSpinner size="lg" />);
    expect(screen.getByRole('status').querySelector('svg')).toHaveClass('w-12', 'h-12');

    rerender(<LoadingSpinner size="xl" />);
    expect(screen.getByRole('status').querySelector('svg')).toHaveClass('w-16', 'h-16');
  });

  it('renders with different colors', () => {
    const { rerender } = render(<LoadingSpinner color="primary" />);
    expect(screen.getByRole('status').querySelector('svg')).toHaveClass('text-blue-600');

    rerender(<LoadingSpinner color="secondary" />);
    expect(screen.getByRole('status').querySelector('svg')).toHaveClass('text-gray-600');

    rerender(<LoadingSpinner color="white" />);
    expect(screen.getByRole('status').querySelector('svg')).toHaveClass('text-white');
  });

  it('renders with custom message', () => {
    render(<LoadingSpinner message="Loading data..." />);
    expect(screen.getByText('Loading data...')).toBeInTheDocument();
  });

  it('renders fullscreen mode', () => {
    render(<LoadingSpinner fullScreen />);
    const container = screen.getByRole('status').parentElement;
    expect(container).toHaveClass('fixed', 'inset-0', 'z-50');
  });

  it('renders with custom className', () => {
    render(<LoadingSpinner className="custom-class" />);
    expect(screen.getByRole('status')).toHaveClass('custom-class');
  });

  it('has proper accessibility attributes', () => {
    render(<LoadingSpinner />);
    const spinner = screen.getByRole('status');
    expect(spinner).toHaveAttribute('aria-label', 'Loading');
  });
});
