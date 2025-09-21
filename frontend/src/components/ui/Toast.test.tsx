import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor, act } from '@testing-library/react';
import Toast, { ToastContainer, useToast } from './Toast';
import React from 'react';

// Mock component to test useToast hook
const TestComponent: React.FC = () => {
  const toast = useToast();
  
  return (
    <>
      <button onClick={() => toast.success('Success message')}>Show Success</button>
      <button onClick={() => toast.error('Error message')}>Show Error</button>
      <button onClick={() => toast.warning('Warning message')}>Show Warning</button>
      <button onClick={() => toast.info('Info message')}>Show Info</button>
      <button onClick={() => toast.removeToast('test-id')}>Dismiss</button>
      <button onClick={() => toast.clearToasts()}>Dismiss All</button>
    </>
  );
};

describe('Toast Component', () => {
  beforeEach(() => {
    vi.clearAllTimers();
  });

  it('renders toast with message', () => {
    render(
      <Toast
        id="test-toast"
        message="Test message"
        type="success"
        onClose={() => {}}
      />
    );
    expect(screen.getByText('Test message')).toBeInTheDocument();
  });

  it('renders with different types', () => {
    const { rerender } = render(
      <Toast id="1" message="Success" type="success" onClose={() => {}} />
    );
    let toast = screen.getByText('Success').closest('div');
    expect(toast).toHaveClass('bg-green-600');

    rerender(
      <Toast id="2" message="Error" type="error" onClose={() => {}} />
    );
    toast = screen.getByText('Error').closest('div');
    expect(toast).toHaveClass('bg-red-600');

    rerender(
      <Toast id="3" message="Warning" type="warning" onClose={() => {}} />
    );
    toast = screen.getByText('Warning').closest('div');
    expect(toast).toHaveClass('bg-yellow-600');

    rerender(
      <Toast id="4" message="Info" type="info" onClose={() => {}} />
    );
    toast = screen.getByText('Info').closest('div');
    expect(toast).toHaveClass('bg-blue-600');
  });

  it('renders with title', () => {
    render(
      <Toast
        id="test"
        message="Message"
        title="Toast Title"
        type="info"
        onClose={() => {}}
      />
    );
    expect(screen.getByText('Toast Title')).toBeInTheDocument();
    expect(screen.getByText('Message')).toBeInTheDocument();
  });

  it('renders with action button', () => {
    const handleAction = vi.fn();
    render(
      <Toast
        id="test"
        message="Message"
        type="info"
        action={{
          label: 'Undo',
          onClick: handleAction
        }}
        onClose={() => {}}
      />
    );
    const actionButton = screen.getByRole('button', { name: 'Undo' });
    expect(actionButton).toBeInTheDocument();
    fireEvent.click(actionButton);
    expect(handleAction).toHaveBeenCalledTimes(1);
  });

  it('calls onClose when close button is clicked', () => {
    const handleClose = vi.fn();
    render(
      <Toast
        id="test"
        message="Message"
        type="info"
        onClose={handleClose}
      />
    );
    const closeButton = screen.getByRole('button', { name: /close/i });
    fireEvent.click(closeButton);
    expect(handleClose).toHaveBeenCalledWith('test');
  });

  it('auto-dismisses after duration', async () => {
    vi.useFakeTimers();
    const handleClose = vi.fn();
    
    render(
      <Toast
        id="test"
        message="Message"
        type="info"
        duration={3000}
        onClose={handleClose}
      />
    );

    expect(handleClose).not.toHaveBeenCalled();
    
    act(() => {
      vi.advanceTimersByTime(3000);
    });
    
    expect(handleClose).toHaveBeenCalledWith('test');
    vi.useRealTimers();
  });

  it('does not auto-dismiss when duration is null', async () => {
    vi.useFakeTimers();
    const handleClose = vi.fn();
    
    render(
      <Toast
        id="test"
        message="Message"
        type="info"
        duration={null}
        onClose={handleClose}
      />
    );

    act(() => {
      vi.advanceTimersByTime(10000);
    });
    
    expect(handleClose).not.toHaveBeenCalled();
    vi.useRealTimers();
  });
});

describe('ToastContainer Component', () => {
  it('renders toasts in correct position', () => {
    const mockToasts = [{
      id: '1',
      message: 'Test toast',
      type: 'info' as const,
      duration: 5000,
      onClose: vi.fn()
    }];

    const { rerender } = render(
      <ToastContainer position="top-right" toasts={mockToasts} />
    );
    let container = document.querySelector('.fixed');
    expect(container).toHaveClass('top-4', 'right-4');

    rerender(<ToastContainer position="top-left" toasts={mockToasts} />);
    container = document.querySelector('.fixed');
    expect(container).toHaveClass('top-4', 'left-4');

    rerender(<ToastContainer position="bottom-right" toasts={mockToasts} />);
    container = document.querySelector('.fixed');
    expect(container).toHaveClass('bottom-4', 'right-4');

    rerender(<ToastContainer position="bottom-left" toasts={mockToasts} />);
    container = document.querySelector('.fixed');
    expect(container).toHaveClass('bottom-4', 'left-4');

    rerender(<ToastContainer position="top-center" toasts={mockToasts} />);
    container = document.querySelector('.fixed');
    expect(container).toHaveClass('top-4', 'left-1/2');

    rerender(<ToastContainer position="bottom-center" toasts={mockToasts} />);
    container = document.querySelector('.fixed');
    expect(container).toHaveClass('bottom-4', 'left-1/2');
  });

  it('renders multiple toasts', () => {
    const mockToasts = [
      {
        id: '1',
        message: 'First toast',
        type: 'success' as const,
        duration: 5000,
        onClose: vi.fn()
      },
      {
        id: '2',
        message: 'Second toast',
        type: 'error' as const,
        duration: 5000,
        onClose: vi.fn()
      }
    ];

    render(<ToastContainer toasts={mockToasts} />);
    
    expect(screen.getByText('First toast')).toBeInTheDocument();
    expect(screen.getByText('Second toast')).toBeInTheDocument();
  });
});

describe('useToast Hook', () => {
  // Note: The useToast hook actually manages its own toast state and doesn't 
  // directly render toasts. It returns methods to add/remove toasts that would
  // be used by a parent component managing the ToastContainer.
  // These tests verify the hook's returned methods work correctly.

  it('returns expected toast methods', () => {
    let hookResult: any;
    
    const TestWrapper: React.FC = () => {
      hookResult = useToast();
      return null;
    };

    render(<TestWrapper />);

    expect(hookResult).toHaveProperty('success');
    expect(hookResult).toHaveProperty('error');
    expect(hookResult).toHaveProperty('warning');
    expect(hookResult).toHaveProperty('info');
    expect(hookResult).toHaveProperty('removeToast');
    expect(hookResult).toHaveProperty('clearToasts');
    expect(typeof hookResult.success).toBe('function');
    expect(typeof hookResult.error).toBe('function');
    expect(typeof hookResult.warning).toBe('function');
    expect(typeof hookResult.info).toBe('function');
    expect(typeof hookResult.removeToast).toBe('function');
    expect(typeof hookResult.clearToasts).toBe('function');
  });

  it('success method returns toast object', () => {
    let hookResult: any;
    
    const TestWrapper: React.FC = () => {
      hookResult = useToast();
      return null;
    };

    render(<TestWrapper />);

    const toast = hookResult.success('Test message');
    expect(toast).toHaveProperty('id');
    expect(toast).toHaveProperty('message', 'Test message');
    expect(toast).toHaveProperty('type', 'success');
  });

  it('error method returns toast object', () => {
    let hookResult: any;
    
    const TestWrapper: React.FC = () => {
      hookResult = useToast();
      return null;
    };

    render(<TestWrapper />);

    const toast = hookResult.error('Error message');
    expect(toast).toHaveProperty('id');
    expect(toast).toHaveProperty('message', 'Error message');
    expect(toast).toHaveProperty('type', 'error');
  });

  it('warning method returns toast object', () => {
    let hookResult: any;
    
    const TestWrapper: React.FC = () => {
      hookResult = useToast();
      return null;
    };

    render(<TestWrapper />);

    const toast = hookResult.warning('Warning message');
    expect(toast).toHaveProperty('id');
    expect(toast).toHaveProperty('message', 'Warning message');
    expect(toast).toHaveProperty('type', 'warning');
  });

  it('info method returns toast object', () => {
    let hookResult: any;
    
    const TestWrapper: React.FC = () => {
      hookResult = useToast();
      return null;
    };

    render(<TestWrapper />);

    const toast = hookResult.info('Info message');
    expect(toast).toHaveProperty('id');
    expect(toast).toHaveProperty('message', 'Info message');
    expect(toast).toHaveProperty('type', 'info');
  });
});
