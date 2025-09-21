import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import Dropdown from './Dropdown';
import React from 'react';

describe('Dropdown Component', () => {
  const mockOptions = [
    { value: 'option1', label: 'Option 1' },
    { value: 'option2', label: 'Option 2' },
    { value: 'option3', label: 'Option 3' },
  ];

  const mockOptionsWithIcons = [
    { value: 'option1', label: 'Option 1', icon: '🔵' },
    { value: 'option2', label: 'Option 2', icon: '🔴' },
    { value: 'option3', label: 'Option 3', icon: '🟢' },
  ];

  const mockOptionsWithDescriptions = [
    { value: 'option1', label: 'Option 1', description: 'First option description' },
    { value: 'option2', label: 'Option 2', description: 'Second option description' },
    { value: 'option3', label: 'Option 3', description: 'Third option description' },
  ];

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders with placeholder', () => {
    render(
      <Dropdown
        options={mockOptions}
        value=""
        onChange={() => {}}
        placeholder="Select an option"
      />
    );
    expect(screen.getByText('Select an option')).toBeInTheDocument();
  });

  it('renders with label', () => {
    render(
      <Dropdown
        options={mockOptions}
        value=""
        onChange={() => {}}
        label="Choose Option"
      />
    );
    expect(screen.getByText('Choose Option')).toBeInTheDocument();
  });

  it('renders with required indicator', () => {
    render(
      <Dropdown
        options={mockOptions}
        value=""
        onChange={() => {}}
        label="Choose Option"
        required
      />
    );
    expect(screen.getByText('*')).toBeInTheDocument();
  });

  it('opens dropdown when clicked', () => {
    render(
      <Dropdown
        options={mockOptions}
        value=""
        onChange={() => {}}
        placeholder="Select an option"
      />
    );
    
    const trigger = screen.getByText('Select an option');
    fireEvent.click(trigger);
    
    expect(screen.getByText('Option 1')).toBeInTheDocument();
    expect(screen.getByText('Option 2')).toBeInTheDocument();
    expect(screen.getByText('Option 3')).toBeInTheDocument();
  });

  it('closes dropdown when clicking outside', async () => {
    render(
      <div>
        <Dropdown
          options={mockOptions}
          value=""
          onChange={() => {}}
          placeholder="Select an option"
        />
        <button>Outside button</button>
      </div>
    );
    
    const trigger = screen.getByText('Select an option');
    fireEvent.click(trigger);
    
    expect(screen.getByText('Option 1')).toBeInTheDocument();
    
    // Click outside
    fireEvent.click(screen.getByText('Outside button'));
    
    await waitFor(() => {
      expect(screen.queryByText('Option 1')).not.toBeInTheDocument();
    });
  });

  it('selects single option', () => {
    const handleChange = vi.fn();
    render(
      <Dropdown
        options={mockOptions}
        value=""
        onChange={handleChange}
        placeholder="Select an option"
      />
    );
    
    const trigger = screen.getByText('Select an option');
    fireEvent.click(trigger);
    
    const option = screen.getByText('Option 2');
    fireEvent.click(option);
    
    expect(handleChange).toHaveBeenCalledWith('option2');
  });

  it('displays selected value', () => {
    const { rerender } = render(
      <Dropdown
        options={mockOptions}
        value="option2"
        onChange={() => {}}
        placeholder="Select an option"
      />
    );
    
    expect(screen.getByText('Option 2')).toBeInTheDocument();
    
    rerender(
      <Dropdown
        options={mockOptions}
        value="option3"
        onChange={() => {}}
        placeholder="Select an option"
      />
    );
    
    expect(screen.getByText('Option 3')).toBeInTheDocument();
  });

  it('handles multiple selection', () => {
    const handleChange = vi.fn();
    render(
      <Dropdown
        options={mockOptions}
        value={[]}
        onChange={handleChange}
        multiple
        placeholder="Select options"
      />
    );
    
    const trigger = screen.getByText('Select options');
    fireEvent.click(trigger);
    
    const option1 = screen.getByText('Option 1');
    const option2 = screen.getByText('Option 2');
    
    fireEvent.click(option1);
    expect(handleChange).toHaveBeenCalledWith(['option1']);
    
    // Simulate the component rerendering with new value
    const { rerender } = render(
      <Dropdown
        options={mockOptions}
        value={['option1']}
        onChange={handleChange}
        multiple
        placeholder="Select options"
      />
    );
    
    fireEvent.click(screen.getByText('Option 1'));
    fireEvent.click(option2);
    expect(handleChange).toHaveBeenCalledWith(['option1', 'option2']);
  });

  it('displays multiple selected values', () => {
    render(
      <Dropdown
        options={mockOptions}
        value={['option1', 'option3']}
        onChange={() => {}}
        multiple
        placeholder="Select options"
      />
    );
    
    expect(screen.getByText('Option 1, Option 3')).toBeInTheDocument();
  });

  it('filters options when searchable', () => {
    render(
      <Dropdown
        options={mockOptions}
        value=""
        onChange={() => {}}
        searchable
        placeholder="Select an option"
      />
    );
    
    const trigger = screen.getByPlaceholderText('Select an option');
    fireEvent.click(trigger);
    
    // Type to filter
    fireEvent.change(trigger, { target: { value: '2' } });
    
    expect(screen.queryByText('Option 1')).not.toBeInTheDocument();
    expect(screen.getByText('Option 2')).toBeInTheDocument();
    expect(screen.queryByText('Option 3')).not.toBeInTheDocument();
  });

  it('shows no results message when filter has no matches', () => {
    render(
      <Dropdown
        options={mockOptions}
        value=""
        onChange={() => {}}
        searchable
        placeholder="Select an option"
      />
    );
    
    const trigger = screen.getByPlaceholderText('Select an option');
    fireEvent.click(trigger);
    
    // Type to filter with no matches
    fireEvent.change(trigger, { target: { value: 'xyz' } });
    
    expect(screen.getByText('No options found')).toBeInTheDocument();
  });

  it('clears selection when clearable', () => {
    const handleChange = vi.fn();
    render(
      <Dropdown
        options={mockOptions}
        value="option2"
        onChange={handleChange}
        clearable
        placeholder="Select an option"
      />
    );
    
    const clearButton = screen.getByRole('button', { name: /clear/i });
    fireEvent.click(clearButton);
    
    expect(handleChange).toHaveBeenCalledWith('');
  });

  it('clears multiple selection when clearable', () => {
    const handleChange = vi.fn();
    render(
      <Dropdown
        options={mockOptions}
        value={['option1', 'option2']}
        onChange={handleChange}
        multiple
        clearable
        placeholder="Select options"
      />
    );
    
    const clearButton = screen.getByRole('button', { name: /clear/i });
    fireEvent.click(clearButton);
    
    expect(handleChange).toHaveBeenCalledWith([]);
  });

  it('renders options with icons', () => {
    render(
      <Dropdown
        options={mockOptionsWithIcons}
        value=""
        onChange={() => {}}
        placeholder="Select an option"
      />
    );
    
    const trigger = screen.getByText('Select an option');
    fireEvent.click(trigger);
    
    expect(screen.getByText('🔵')).toBeInTheDocument();
    expect(screen.getByText('🔴')).toBeInTheDocument();
    expect(screen.getByText('🟢')).toBeInTheDocument();
  });

  it('renders options with descriptions', () => {
    render(
      <Dropdown
        options={mockOptionsWithDescriptions}
        value=""
        onChange={() => {}}
        placeholder="Select an option"
      />
    );
    
    const trigger = screen.getByText('Select an option');
    fireEvent.click(trigger);
    
    expect(screen.getByText('First option description')).toBeInTheDocument();
    expect(screen.getByText('Second option description')).toBeInTheDocument();
    expect(screen.getByText('Third option description')).toBeInTheDocument();
  });

  it('disables dropdown when disabled prop is true', () => {
    const handleChange = vi.fn();
    render(
      <Dropdown
        options={mockOptions}
        value=""
        onChange={handleChange}
        disabled
        placeholder="Select an option"
      />
    );
    
    const trigger = screen.getByText('Select an option').closest('button');
    expect(trigger).toBeDisabled();
    
    fireEvent.click(trigger!);
    expect(handleChange).not.toHaveBeenCalled();
  });

  it('disables specific options', () => {
    const optionsWithDisabled = [
      { value: 'option1', label: 'Option 1', disabled: false },
      { value: 'option2', label: 'Option 2', disabled: true },
      { value: 'option3', label: 'Option 3', disabled: false },
    ];
    
    const handleChange = vi.fn();
    render(
      <Dropdown
        options={optionsWithDisabled}
        value=""
        onChange={handleChange}
        placeholder="Select an option"
      />
    );
    
    const trigger = screen.getByText('Select an option');
    fireEvent.click(trigger);
    
    const option2 = screen.getByText('Option 2');
    expect(option2.closest('button')).toHaveClass('opacity-50', 'cursor-not-allowed');
    
    fireEvent.click(option2);
    expect(handleChange).not.toHaveBeenCalled();
  });

  it('displays error message', () => {
    render(
      <Dropdown
        options={mockOptions}
        value=""
        onChange={() => {}}
        error="Please select an option"
        placeholder="Select an option"
      />
    );
    
    expect(screen.getByText('Please select an option')).toBeInTheDocument();
  });

  it('displays hint message', () => {
    render(
      <Dropdown
        options={mockOptions}
        value=""
        onChange={() => {}}
        hint="Choose your preferred option"
        placeholder="Select an option"
      />
    );
    
    expect(screen.getByText('Choose your preferred option')).toBeInTheDocument();
  });

  it('applies error styling when error is present', () => {
    render(
      <Dropdown
        options={mockOptions}
        value=""
        onChange={() => {}}
        error="Error message"
        placeholder="Select an option"
      />
    );
    
    const trigger = screen.getByText('Select an option').closest('button');
    expect(trigger).toHaveClass('border-red-500');
  });

  it('handles different sizes', () => {
    const { rerender } = render(
      <Dropdown
        options={mockOptions}
        value=""
        onChange={() => {}}
        size="sm"
        placeholder="Small dropdown"
      />
    );
    
    let trigger = screen.getByText('Small dropdown').closest('button');
    expect(trigger).toHaveClass('h-8', 'text-sm');
    
    rerender(
      <Dropdown
        options={mockOptions}
        value=""
        onChange={() => {}}
        size="md"
        placeholder="Medium dropdown"
      />
    );
    
    trigger = screen.getByText('Medium dropdown').closest('button');
    expect(trigger).toHaveClass('h-10');
    
    rerender(
      <Dropdown
        options={mockOptions}
        value=""
        onChange={() => {}}
        size="lg"
        placeholder="Large dropdown"
      />
    );
    
    trigger = screen.getByText('Large dropdown').closest('button');
    expect(trigger).toHaveClass('h-12', 'text-lg');
  });

  it('handles full width prop', () => {
    render(
      <Dropdown
        options={mockOptions}
        value=""
        onChange={() => {}}
        fullWidth
        placeholder="Full width dropdown"
      />
    );
    
    const container = screen.getByText('Full width dropdown').closest('div');
    expect(container?.parentElement).toHaveClass('w-full');
  });

  it('supports keyboard navigation', async () => {
    const handleChange = vi.fn();
    render(
      <Dropdown
        options={mockOptions}
        value=""
        onChange={handleChange}
        placeholder="Select an option"
      />
    );
    
    const trigger = screen.getByText('Select an option');
    trigger.focus();
    
    // Open dropdown with Enter
    fireEvent.keyDown(trigger, { key: 'Enter' });
    expect(screen.getByText('Option 1')).toBeInTheDocument();
    
    // Navigate down
    fireEvent.keyDown(document.activeElement!, { key: 'ArrowDown' });
    fireEvent.keyDown(document.activeElement!, { key: 'ArrowDown' });
    
    // Select with Enter
    fireEvent.keyDown(document.activeElement!, { key: 'Enter' });
    expect(handleChange).toHaveBeenCalledWith('option2');
  });

  it('closes dropdown with Escape key', () => {
    render(
      <Dropdown
        options={mockOptions}
        value=""
        onChange={() => {}}
        placeholder="Select an option"
      />
    );
    
    const trigger = screen.getByText('Select an option');
    fireEvent.click(trigger);
    
    expect(screen.getByText('Option 1')).toBeInTheDocument();
    
    fireEvent.keyDown(document.activeElement!, { key: 'Escape' });
    
    expect(screen.queryByText('Option 1')).not.toBeInTheDocument();
  });
});
