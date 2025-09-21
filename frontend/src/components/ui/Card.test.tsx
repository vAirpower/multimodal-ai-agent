import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import Card, { CardSection, CardGrid } from './Card';

describe('Card Component', () => {
  it('renders card with children', () => {
    render(
      <Card>
        <p>Card content</p>
      </Card>
    );
    expect(screen.getByText('Card content')).toBeInTheDocument();
  });

  it('renders with different variants', () => {
    const { rerender } = render(<Card variant="default">Default</Card>);
    let card = screen.getByText('Default').parentElement?.parentElement;
    expect(card).toHaveClass('bg-gray-800');

    rerender(<Card variant="bordered">Bordered</Card>);
    card = screen.getByText('Bordered').parentElement?.parentElement;
    expect(card).toHaveClass('border-2', 'border-gray-600');

    rerender(<Card variant="elevated">Elevated</Card>);
    card = screen.getByText('Elevated').parentElement?.parentElement;
    expect(card).toHaveClass('shadow-xl');

    rerender(<Card variant="gradient">Gradient</Card>);
    card = screen.getByText('Gradient').parentElement?.parentElement;
    expect(card).toHaveClass('bg-gradient-to-br');
  });

  it('renders with title and subtitle', () => {
    render(
      <Card title="Card Title" subtitle="Card Subtitle">
        Content
      </Card>
    );
    expect(screen.getByText('Card Title')).toBeInTheDocument();
    expect(screen.getByText('Card Subtitle')).toBeInTheDocument();
  });

  it('renders with icon', () => {
    const Icon = () => <svg data-testid="header-icon" />;
    render(
      <Card title="Title" icon={<Icon />}>
        Content
      </Card>
    );
    expect(screen.getByTestId('header-icon')).toBeInTheDocument();
  });

  it('renders with header action', () => {
    render(
      <Card 
        title="Title" 
        headerAction={<button>Action</button>}
      >
        Content
      </Card>
    );
    expect(screen.getByRole('button', { name: 'Action' })).toBeInTheDocument();
  });

  it('renders with footer', () => {
    render(
      <Card footer={<div>Footer content</div>}>
        Content
      </Card>
    );
    expect(screen.getByText('Footer content')).toBeInTheDocument();
  });

  it('handles hoverable state', () => {
    render(
      <Card hoverable>
        Hoverable card
      </Card>
    );
    const card = screen.getByText('Hoverable card').parentElement?.parentElement;
    expect(card).toHaveClass('hover:shadow-lg', 'hover:border-gray-600');
  });

  it('handles clickable state', () => {
    const handleClick = vi.fn();
    render(
      <Card onClick={handleClick}>
        Clickable card
      </Card>
    );
    const card = screen.getByText('Clickable card').closest('button');
    expect(card).toHaveClass('cursor-pointer');
  });

  it('shows selected state', () => {
    render(
      <Card selected={true}>
        Selected card
      </Card>
    );
    const card = screen.getByText('Selected card').parentElement?.parentElement;
    expect(card).toHaveClass('ring-2', 'ring-blue-500');
  });

  it('handles onClick event', () => {
    const handleClick = vi.fn();
    render(
      <Card onClick={handleClick}>
        Clickable card
      </Card>
    );
    fireEvent.click(screen.getByText('Clickable card'));
    expect(handleClick).toHaveBeenCalledTimes(1);
  });

  it('applies custom className', () => {
    render(
      <Card className="custom-class">
        Content
      </Card>
    );
    const card = screen.getByText('Content').parentElement?.parentElement;
    expect(card).toHaveClass('custom-class');
  });

  it('has proper spacing with padding prop', () => {
    const { rerender } = render(<Card padding="none">No padding</Card>);
    let contentDiv = screen.getByText('No padding').parentElement;
    expect(contentDiv).not.toHaveClass('p-4');

    rerender(<Card padding="md">With padding</Card>);
    contentDiv = screen.getByText('With padding').parentElement;
    expect(contentDiv).toHaveClass('p-4');

    rerender(<Card padding="lg">Large padding</Card>);
    contentDiv = screen.getByText('Large padding').parentElement;
    expect(contentDiv).toHaveClass('p-6');
  });
});

describe('CardSection Component', () => {
  it('renders section with title', () => {
    render(
      <CardSection title="Section Title">
        Section content
      </CardSection>
    );
    expect(screen.getByText('Section Title')).toBeInTheDocument();
    expect(screen.getByText('Section content')).toBeInTheDocument();
  });

  it('renders section without title', () => {
    render(
      <CardSection>
        Section content only
      </CardSection>
    );
    expect(screen.getByText('Section content only')).toBeInTheDocument();
  });

  it('applies custom className', () => {
    render(
      <CardSection className="custom-section">
        Custom section
      </CardSection>
    );
    const section = screen.getByText('Custom section').parentElement?.parentElement;
    expect(section).toHaveClass('custom-section');
  });
});

describe('CardGrid Component', () => {
  it('renders grid with children', () => {
    render(
      <CardGrid>
        <Card>Card 1</Card>
        <Card>Card 2</Card>
        <Card>Card 3</Card>
      </CardGrid>
    );
    expect(screen.getByText('Card 1')).toBeInTheDocument();
    expect(screen.getByText('Card 2')).toBeInTheDocument();
    expect(screen.getByText('Card 3')).toBeInTheDocument();
  });

  it('applies different column configurations', () => {
    const { rerender } = render(
      <CardGrid columns={2}>
        <Card>Card</Card>
      </CardGrid>
    );
    let grid = screen.getByText('Card').closest('div')?.parentElement;
    expect(grid).toHaveClass('md:grid-cols-2');

    rerender(
      <CardGrid columns={3}>
        <Card>Card</Card>
      </CardGrid>
    );
    grid = screen.getByText('Card').closest('div')?.parentElement;
    expect(grid).toHaveClass('lg:grid-cols-3');

    rerender(
      <CardGrid columns={4}>
        <Card>Card</Card>
      </CardGrid>
    );
    grid = screen.getByText('Card').closest('div')?.parentElement;
    expect(grid).toHaveClass('xl:grid-cols-4');
  });

  it('applies custom gap size', () => {
    const { rerender } = render(
      <CardGrid gap="sm">
        <Card>Card</Card>
      </CardGrid>
    );
    let grid = screen.getByText('Card').closest('div')?.parentElement;
    expect(grid).toHaveClass('gap-2');

    rerender(
      <CardGrid gap="md">
        <Card>Card</Card>
      </CardGrid>
    );
    grid = screen.getByText('Card').closest('div')?.parentElement;
    expect(grid).toHaveClass('gap-4');

    rerender(
      <CardGrid gap="lg">
        <Card>Card</Card>
      </CardGrid>
    );
    grid = screen.getByText('Card').closest('div')?.parentElement;
    expect(grid).toHaveClass('gap-6');
  });

  it('applies custom className', () => {
    render(
      <CardGrid className="custom-grid">
        <Card>Card</Card>
      </CardGrid>
    );
    const grid = screen.getByText('Card').closest('div')?.parentElement;
    expect(grid).toHaveClass('custom-grid');
  });
});
