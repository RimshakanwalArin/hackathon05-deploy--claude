// [T027] Error Boundary Component
// React error boundary for catching errors in component tree

import React, { ReactNode, ErrorInfo } from 'react';

interface Props {
  children: ReactNode;
  fallback?: (error: Error, reset: () => void) => ReactNode;
}

interface State {
  hasError: boolean;
  error: Error | null;
}

export class ErrorBoundary extends React.Component<Props, State> {
  public constructor(props: Props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  public static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  public componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error('Error caught by boundary:', error, errorInfo);
  }

  private handleReset = () => {
    this.setState({ hasError: false, error: null });
  };

  public render() {
    if (this.state.hasError && this.state.error) {
      if (this.props.fallback) {
        return this.props.fallback(this.state.error, this.handleReset);
      }

      return (
        <div className="error-boundary">
          <div className="error-container">
            <h2>Something went wrong</h2>
            <p className="error-message">{this.state.error.message}</p>
            <button className="error-button" onClick={this.handleReset}>
              Try again
            </button>
          </div>

          <style jsx>{`
            .error-boundary {
              display: flex;
              align-items: center;
              justify-content: center;
              min-height: 400px;
              padding: 2rem;
            }

            .error-container {
              max-width: 500px;
              padding: 2rem;
              background-color: #ffebee;
              border: 1px solid #ef5350;
              border-radius: 4px;
              text-align: center;
            }

            .error-container h2 {
              margin: 0 0 1rem;
              color: #c62828;
              font-size: 1.5rem;
            }

            .error-message {
              margin: 0 0 1.5rem;
              color: #d32f2f;
              font-family: monospace;
              font-size: 0.9rem;
              line-height: 1.4;
              word-break: break-word;
            }

            .error-button {
              padding: 0.75rem 1.5rem;
              background-color: #d32f2f;
              color: #fff;
              border: none;
              border-radius: 4px;
              cursor: pointer;
              font-size: 1rem;
              transition: background-color 0.2s ease;
            }

            .error-button:hover {
              background-color: #b71c1c;
            }
          `}</style>
        </div>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary;
