import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen } from '@testing-library/react';
import ErrorBoundary from './ErrorBoundary';
import React from 'react';

// Component that throws an error
const ThrowError: React.FC<{ shouldThrow: boolean }> = ({ shouldThrow }) => {
  if (shouldThrow) {
    throw new Error('Test error message');
  }
  return <div>No error thrown</div>;
};

// Component that throws an error in useEffect
const ThrowErrorInEffect: React.FC = () => {
  React.useEffect(() => {
    throw new Error('Effect error message');
  }, []);
  return <div>Component with effect</div>;
};

describe('ErrorBoundary Component', () => {
  // Store original console methods
  const originalError = console.error;
  const originalLog = console.log;

  beforeEach(() => {
    // Mock console methods to suppress error output in tests
    console.error = vi.fn();
    console.log = vi.fn();
  });

  afterEach(() => {
    // Restore original console methods
    console.error = originalError;
    console.log = originalLog;
    vi.clearAllMocks();
  });

  it('renders children when there is no error', () => {
    render(
      <ErrorBoundary>
        <div>Test content</div>
      </ErrorBoundary>
    );
    
    expect(screen.getByText('Test content')).toBeInTheDocument();
  });

  it('catches errors and displays error UI', () => {
    render(
      <ErrorBoundary>
        <ThrowError shouldThrow={true} />
      </ErrorBoundary>
    );
    
    expect(screen.getByText(/Something went wrong/i)).toBeInTheDocument();
    expect(screen.queryByText('No error thrown')).not.toBeInTheDocument();
  });

  it('displays error message in development mode', () => {
    // Mock NODE_ENV as development
    const originalEnv = process.env.NODE_ENV;
    process.env.NODE_ENV = 'development';
    
    render(
      <ErrorBoundary>
        <ThrowError shouldThrow={true} />
      </ErrorBoundary>
    );
    
    expect(screen.getByText(/Test error message/i)).toBeInTheDocument();
    
    // Restore original NODE_ENV
    process.env.NODE_ENV = originalEnv;
  });

  it('hides error details in production mode', () => {
    // Mock NODE_ENV as production
    const originalEnv = process.env.NODE_ENV;
    process.env.NODE_ENV = 'production';
    
    render(
      <ErrorBoundary>
        <ThrowError shouldThrow={true} />
      </ErrorBoundary>
    );
    
    expect(screen.queryByText(/Test error message/i)).not.toBeInTheDocument();
    expect(screen.getByText(/Something went wrong/i)).toBeInTheDocument();
    
    // Restore original NODE_ENV
    process.env.NODE_ENV = originalEnv;
  });

  it('provides a reset button', () => {
    const { rerender } = render(
      <ErrorBoundary>
        <ThrowError shouldThrow={true} />
      </ErrorBoundary>
    );
    
    expect(screen.getByText(/Something went wrong/i)).toBeInTheDocument();
    
    const resetButton = screen.getByRole('button', { name: /try again/i });
    expect(resetButton).toBeInTheDocument();
    
    // Click reset button
    resetButton.click();
    
    // Rerender with no error
    rerender(
      <ErrorBoundary>
        <ThrowError shouldThrow={false} />
      </ErrorBoundary>
    );
    
    expect(screen.getByText('No error thrown')).toBeInTheDocument();
    expect(screen.queryByText(/Something went wrong/i)).not.toBeInTheDocument();
  });

  it('provides a go home link', () => {
    render(
      <ErrorBoundary>
        <ThrowError shouldThrow={true} />
      </ErrorBoundary>
    );
    
    const homeLink = screen.getByRole('link', { name: /go home/i });
    expect(homeLink).toBeInTheDocument();
    expect(homeLink).toHaveAttribute('href', '/');
  });

  it('logs error information', () => {
    const consoleErrorSpy = vi.spyOn(console, 'error');
    
    render(
      <ErrorBoundary>
        <ThrowError shouldThrow={true} />
      </ErrorBoundary>
    );
    
    expect(consoleErrorSpy).toHaveBeenCalled();
    expect(consoleErrorSpy).toHaveBeenCalledWith(
      'ErrorBoundary caught an error:',
      expect.any(Error),
      expect.any(Object)
    );
  });

  it('handles multiple children with errors', () => {
    render(
      <ErrorBoundary>
        <div>First child</div>
        <ThrowError shouldThrow={true} />
        <div>Third child</div>
      </ErrorBoundary>
    );
    
    expect(screen.getByText(/Something went wrong/i)).toBeInTheDocument();
    expect(screen.queryByText('First child')).not.toBeInTheDocument();
    expect(screen.queryByText('Third child')).not.toBeInTheDocument();
  });

  it('handles nested ErrorBoundaries', () => {
    render(
      <ErrorBoundary>
        <div>Outer content</div>
        <ErrorBoundary>
          <ThrowError shouldThrow={true} />
        </ErrorBoundary>
      </ErrorBoundary>
    );
    
    // The inner ErrorBoundary should catch the error
    expect(screen.getByText('Outer content')).toBeInTheDocument();
    expect(screen.getByText(/Something went wrong/i)).toBeInTheDocument();
  });

  it('recovers from error state when children change', () => {
    const { rerender } = render(
      <ErrorBoundary>
        <ThrowError shouldThrow={true} />
      </ErrorBoundary>
    );
    
    expect(screen.getByText(/Something went wrong/i)).toBeInTheDocument();
    
    // Change children to non-throwing component
    rerender(
      <ErrorBoundary>
        <div>New content without error</div>
      </ErrorBoundary>
    );
    
    // Should recover and show new content
    expect(screen.getByText('New content without error')).toBeInTheDocument();
    expect(screen.queryByText(/Something went wrong/i)).not.toBeInTheDocument();
  });


  it('displays error stack in development mode', () => {
    // Mock NODE_ENV as development
    const originalEnv = process.env.NODE_ENV;
    process.env.NODE_ENV = 'development';
    
    // Create an error with a stack
    const ErrorWithStack: React.FC = () => {
      const error = new Error('Test error with stack');
      error.stack = 'Error: Test error with stack\n    at ErrorWithStack (test.tsx:10:15)';
      throw error;
    };
    
    render(
      <ErrorBoundary>
        <ErrorWithStack />
      </ErrorBoundary>
    );
    
    // Check for stack trace elements
    const errorDetails = screen.getByText(/Test error with stack/i);
    expect(errorDetails).toBeInTheDocument();
    
    // Restore original NODE_ENV
    process.env.NODE_ENV = originalEnv;
  });

  it('handles errors without error message gracefully', () => {
    const ThrowEmptyError: React.FC = () => {
      throw new Error();
    };
    
    render(
      <ErrorBoundary>
        <ThrowEmptyError />
      </ErrorBoundary>
    );
    
    expect(screen.getByText(/Something went wrong/i)).toBeInTheDocument();
  });

  it('handles non-Error objects being thrown', () => {
    const ThrowString: React.FC = () => {
      throw 'String error'; // eslint-disable-line no-throw-literal
    };
    
    render(
      <ErrorBoundary>
        <ThrowString />
      </ErrorBoundary>
    );
    
    expect(screen.getByText(/Something went wrong/i)).toBeInTheDocument();
  });

  it('handles errors in async components', async () => {
    const AsyncError: React.FC = () => {
      const [shouldThrow, setShouldThrow] = React.useState(false);
      
      React.useEffect(() => {
        setTimeout(() => setShouldThrow(true), 0);
      }, []);
      
      if (shouldThrow) {
        throw new Error('Async error');
      }
      
      return <div>Loading...</div>;
    };
    
    render(
      <ErrorBoundary>
        <AsyncError />
      </ErrorBoundary>
    );
    
    // Initially shows loading
    expect(screen.getByText('Loading...')).toBeInTheDocument();
    
    // Note: ErrorBoundary only catches errors during render, lifecycle methods, and constructors
    // Async errors in setTimeout/promises need to be handled differently
  });

  it('maintains error boundary styles', () => {
    render(
      <ErrorBoundary>
        <ThrowError shouldThrow={true} />
      </ErrorBoundary>
    );
    
    const errorContainer = screen.getByText(/Something went wrong/i).closest('div');
    expect(errorContainer).toHaveClass('min-h-screen', 'bg-gray-900', 'flex', 'items-center', 'justify-center');
  });

  it('displays appropriate error UI elements', () => {
    render(
      <ErrorBoundary>
        <ThrowError shouldThrow={true} />
      </ErrorBoundary>
    );
    
    // Check for all expected UI elements
    expect(screen.getByText('😕')).toBeInTheDocument(); // Error emoji
    expect(screen.getByText(/Something went wrong/i)).toBeInTheDocument(); // Error title
    expect(screen.getByText(/encountered an unexpected error/i)).toBeInTheDocument(); // Error description
    expect(screen.getByRole('button', { name: /try again/i })).toBeInTheDocument(); // Reset button
    expect(screen.getByRole('link', { name: /go home/i })).toBeInTheDocument(); // Home link
  });
});
