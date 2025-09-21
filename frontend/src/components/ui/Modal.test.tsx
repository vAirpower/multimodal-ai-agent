import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import Modal from './Modal';

describe('Modal Component', () => {
  it('renders modal when isOpen is true', () => {
    render(
      <Modal isOpen={true} onClose={() => {}}>
        <p>Modal content</p>
      </Modal>
    );
    expect(screen.getByText('Modal content')).toBeInTheDocument();
  });

  it('does not render modal when isOpen is false', () => {
    render(
      <Modal isOpen={false} onClose={() => {}}>
        <p>Modal content</p>
      </Modal>
    );
    expect(screen.queryByText('Modal content')).not.toBeInTheDocument();
  });

  it('renders with title', () => {
    render(
      <Modal isOpen={true} onClose={() => {}} title="Modal Title">
        Content
      </Modal>
    );
    expect(screen.getByText('Modal Title')).toBeInTheDocument();
  });

  it('renders with footer', () => {
    render(
      <Modal 
        isOpen={true} 
        onClose={() => {}} 
        footer={<button>Save</button>}
      >
        Content
      </Modal>
    );
    expect(screen.getByRole('button', { name: 'Save' })).toBeInTheDocument();
  });

  it('calls onClose when close button is clicked', () => {
    const handleClose = vi.fn();
    render(
      <Modal isOpen={true} onClose={handleClose}>
        Content
      </Modal>
    );
    const closeButton = screen.getByRole('button', { name: /close/i });
    fireEvent.click(closeButton);
    expect(handleClose).toHaveBeenCalledTimes(1);
  });

  it('calls onClose when backdrop is clicked', () => {
    const handleClose = vi.fn();
    render(
      <Modal isOpen={true} onClose={handleClose}>
        Content
      </Modal>
    );
    const backdrop = screen.getByText('Content').closest('div')?.parentElement?.parentElement;
    if (backdrop) {
      fireEvent.click(backdrop);
      expect(handleClose).toHaveBeenCalledTimes(1);
    }
  });

  it('does not close when closeOnBackdrop is false', () => {
    const handleClose = vi.fn();
    render(
      <Modal isOpen={true} onClose={handleClose} closeOnBackdrop={false}>
        Content
      </Modal>
    );
    const backdrop = screen.getByText('Content').closest('div')?.parentElement?.parentElement;
    if (backdrop) {
      fireEvent.click(backdrop);
      expect(handleClose).not.toHaveBeenCalled();
    }
  });

  it('calls onClose when Escape key is pressed', () => {
    const handleClose = vi.fn();
    render(
      <Modal isOpen={true} onClose={handleClose}>
        Content
      </Modal>
    );
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(handleClose).toHaveBeenCalledTimes(1);
  });

  it('does not close on Escape when closeOnEscape is false', () => {
    const handleClose = vi.fn();
    render(
      <Modal isOpen={true} onClose={handleClose} closeOnEscape={false}>
        Content
      </Modal>
    );
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(handleClose).not.toHaveBeenCalled();
  });

  it('renders with different sizes', () => {
    const { rerender } = render(
      <Modal isOpen={true} onClose={() => {}} size="sm">
        Small modal
      </Modal>
    );
    let modal = screen.getByText('Small modal').closest('div')?.parentElement;
    expect(modal).toHaveClass('max-w-md');

    rerender(
      <Modal isOpen={true} onClose={() => {}} size="md">
        Medium modal
      </Modal>
    );
    modal = screen.getByText('Medium modal').closest('div')?.parentElement;
    expect(modal).toHaveClass('max-w-lg');

    rerender(
      <Modal isOpen={true} onClose={() => {}} size="lg">
        Large modal
      </Modal>
    );
    modal = screen.getByText('Large modal').closest('div')?.parentElement;
    expect(modal).toHaveClass('max-w-2xl');

    rerender(
      <Modal isOpen={true} onClose={() => {}} size="xl">
        XL modal
      </Modal>
    );
    modal = screen.getByText('XL modal').closest('div')?.parentElement;
    expect(modal).toHaveClass('max-w-4xl');

    rerender(
      <Modal isOpen={true} onClose={() => {}} size="full">
        Full modal
      </Modal>
    );
    modal = screen.getByText('Full modal').closest('div')?.parentElement;
    expect(modal).toHaveClass('max-w-full');
  });

  it('hides close button when showCloseButton is false', () => {
    render(
      <Modal isOpen={true} onClose={() => {}} showCloseButton={false}>
        Content
      </Modal>
    );
    expect(screen.queryByRole('button', { name: /close/i })).not.toBeInTheDocument();
  });

  it('applies custom className', () => {
    render(
      <Modal isOpen={true} onClose={() => {}} className="custom-modal">
        Content
      </Modal>
    );
    const modal = screen.getByText('Content').closest('div')?.parentElement;
    expect(modal).toHaveClass('custom-modal');
  });

  it('has proper accessibility attributes', () => {
    render(
      <Modal isOpen={true} onClose={() => {}} title="Test Modal">
        Content
      </Modal>
    );
    const modal = screen.getByRole('dialog');
    expect(modal).toHaveAttribute('aria-modal', 'true');
    expect(modal).toHaveAttribute('aria-labelledby');
  });

  it('traps focus within modal', async () => {
    render(
      <Modal isOpen={true} onClose={() => {}}>
        <button>First button</button>
        <button>Second button</button>
      </Modal>
    );
    
    const firstButton = screen.getByText('First button');
    const secondButton = screen.getByText('Second button');
    
    // Focus should be trapped within the modal
    firstButton.focus();
    expect(document.activeElement).toBe(firstButton);
    
    // Tab to next element
    fireEvent.keyDown(document.activeElement!, { key: 'Tab' });
    await waitFor(() => {
      expect(document.activeElement).toBe(secondButton);
    });
  });

  it('restores focus when modal closes', async () => {
    const buttonRef = { current: null as HTMLButtonElement | null };
    
    const TestComponent = () => {
      const [isOpen, setIsOpen] = React.useState(false);
      
      return (
        <>
          <button ref={buttonRef} onClick={() => setIsOpen(true)}>
            Open Modal
          </button>
          <Modal isOpen={isOpen} onClose={() => setIsOpen(false)}>
            Modal content
          </Modal>
        </>
      );
    };
    
    const React = await import('react');
    const { rerender } = render(<TestComponent />);
    
    // Focus the button and open modal
    const openButton = screen.getByText('Open Modal');
    openButton.focus();
    fireEvent.click(openButton);
    
    // Close the modal
    const closeButton = screen.getByRole('button', { name: /close/i });
    fireEvent.click(closeButton);
    
    // Focus should return to the open button
    await waitFor(() => {
      expect(document.activeElement).toBe(openButton);
    });
  });
});
