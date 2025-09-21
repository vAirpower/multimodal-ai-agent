import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import Input, { Textarea } from './Input';
import { User } from 'lucide-react';

describe('Input Component', () => {
  it('renders input with label', () => {
    render(<Input label="Username" />);
    expect(screen.getByLabelText('Username')).toBeInTheDocument();
  });

  it('handles value changes', () => {
    const handleChange = vi.fn();
    render(<Input label="Test" onChange={handleChange} />);
    
    const input = screen.getByLabelText('Test');
    fireEvent.change(input, { target: { value: 'test value' } });
    expect(handleChange).toHaveBeenCalled();
  });

  it('shows error message', () => {
    render(<Input label="Email" error="Invalid email address" />);
    expect(screen.getByText('Invalid email address')).toBeInTheDocument();
    expect(screen.getByLabelText('Email')).toHaveClass('border-red-500');
  });

  it('shows success state', () => {
    render(<Input label="Email" success />);
    expect(screen.getByLabelText('Email')).toHaveClass('border-green-500');
  });

  it('shows hint message', () => {
    render(<Input label="Password" hint="Must be at least 8 characters" />);
    expect(screen.getByText('Must be at least 8 characters')).toBeInTheDocument();
  });

  it('renders with left icon', () => {
    render(<Input label="Username" leftIcon={<User data-testid="left-icon" />} />);
    expect(screen.getByTestId('left-icon')).toBeInTheDocument();
  });

  it('renders with right icon', () => {
    render(<Input label="Search" rightIcon={<User data-testid="right-icon" />} />);
    expect(screen.getByTestId('right-icon')).toBeInTheDocument();
  });

  it('toggles password visibility', () => {
    render(<Input label="Password" type="password" />);
    
    const input = screen.getByLabelText('Password');
    const toggleButton = screen.getByRole('button', { name: /toggle password visibility/i });
    
    expect(input).toHaveAttribute('type', 'password');
    
    fireEvent.click(toggleButton);
    expect(input).toHaveAttribute('type', 'text');
    
    fireEvent.click(toggleButton);
    expect(input).toHaveAttribute('type', 'password');
  });

  it('is disabled when disabled prop is true', () => {
    render(<Input label="Disabled" disabled />);
    expect(screen.getByLabelText('Disabled')).toBeDisabled();
    expect(screen.getByLabelText('Disabled')).toHaveClass('opacity-50');
  });

  it('shows required indicator', () => {
    render(<Input label="Required Field" required />);
    expect(screen.getByText('*')).toBeInTheDocument();
  });

  it('renders with different sizes', () => {
    const { rerender } = render(<Input label="Small" size="sm" />);
    expect(screen.getByLabelText('Small')).toHaveClass('py-1', 'px-2.5', 'text-sm');

    rerender(<Input label="Medium" size="md" />);
    expect(screen.getByLabelText('Medium')).toHaveClass('py-2', 'px-3', 'text-sm');

    rerender(<Input label="Large" size="lg" />);
    expect(screen.getByLabelText('Large')).toHaveClass('py-2.5', 'px-3.5', 'text-base');
  });

  it('renders full width', () => {
    render(<Input label="Full" fullWidth />);
    const wrapper = screen.getByLabelText('Full').parentElement?.parentElement;
    expect(wrapper).toHaveClass('w-full');
  });
});

describe('Textarea Component', () => {
  it('renders textarea with label', () => {
    render(<Textarea label="Description" />);
    expect(screen.getByLabelText('Description')).toBeInTheDocument();
    expect(screen.getByLabelText('Description').tagName).toBe('TEXTAREA');
  });

  it('handles value changes', () => {
    const handleChange = vi.fn();
    render(<Textarea label="Comments" onChange={handleChange} />);
    
    const textarea = screen.getByLabelText('Comments');
    fireEvent.change(textarea, { target: { value: 'test content' } });
    expect(handleChange).toHaveBeenCalled();
  });

  it('respects maxLength prop', () => {
    render(<Textarea label="Bio" maxLength={100} value="Hello" />);
    expect(screen.getByLabelText('Bio')).toHaveAttribute('maxLength', '100');
  });

  it('respects rows prop', () => {
    render(<Textarea label="Content" rows={10} />);
    expect(screen.getByLabelText('Content')).toHaveAttribute('rows', '10');
  });

  it('shows error state', () => {
    render(<Textarea label="Message" error="Message is required" />);
    expect(screen.getByText('Message is required')).toBeInTheDocument();
    expect(screen.getByLabelText('Message')).toHaveClass('border-red-500');
  });

  it('is disabled when disabled prop is true', () => {
    render(<Textarea label="Disabled" disabled />);
    expect(screen.getByLabelText('Disabled')).toBeDisabled();
  });

  it('shows required indicator', () => {
    render(<Textarea label="Required" required />);
    expect(screen.getByText('*')).toBeInTheDocument();
  });
});
