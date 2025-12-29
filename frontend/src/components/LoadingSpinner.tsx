// [T027] Loading Spinner Component
// Reusable loading indicator

import React from 'react';

export interface LoadingSpinnerProps {
  size?: 'small' | 'medium' | 'large';
  fullScreen?: boolean;
  label?: string;
}

export function LoadingSpinner({
  size = 'medium',
  fullScreen = false,
  label = 'Loading...',
}: LoadingSpinnerProps) {
  const sizeMap = {
    small: '24px',
    medium: '40px',
    large: '60px',
  };

  const spinnerSize = sizeMap[size];

  const content = (
    <div className="spinner-wrapper">
      <div className="spinner" style={{ width: spinnerSize, height: spinnerSize }} />
      {label && <p className="spinner-label">{label}</p>}

      <style jsx>{`
        .spinner-wrapper {
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          gap: 1rem;
        }

        .spinner {
          border: 3px solid #f3f3f3;
          border-top: 3px solid #1976d2;
          border-radius: 50%;
          animation: spin 1s linear infinite;
        }

        .spinner-label {
          margin: 0;
          color: #666;
          font-size: 0.95rem;
        }

        @keyframes spin {
          0% {
            transform: rotate(0deg);
          }
          100% {
            transform: rotate(360deg);
          }
        }
      `}</style>
    </div>
  );

  if (fullScreen) {
    return (
      <div className="spinner-fullscreen">
        {content}
        <style jsx>{`
          .spinner-fullscreen {
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            display: flex;
            align-items: center;
            justify-content: center;
            background-color: rgba(255, 255, 255, 0.9);
            z-index: 1000;
          }
        `}</style>
      </div>
    );
  }

  return content;
}

export default LoadingSpinner;
