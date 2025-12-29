// [T027] Notification Container Component
// Displays global notifications/toasts

import React, { useEffect } from 'react';
import { useNotifications } from '@/context';

export function NotificationContainer() {
  const { notifications, removeNotification } = useNotifications();

  return (
    <div className="notification-container">
      {notifications.map((notification) => (
        <div
          key={notification.id}
          className={`notification notification-${notification.type}`}
          role="alert"
        >
          <div className="notification-content">
            <div className="notification-header">
              <strong>{notification.title}</strong>
              <button
                className="notification-close"
                onClick={() => removeNotification(notification.id)}
                aria-label="Close"
              >
                ✕
              </button>
            </div>
            <p className="notification-message">{notification.message}</p>
            {notification.action_url && (
              <a href={notification.action_url} className="notification-action">
                View Details →
              </a>
            )}
          </div>
        </div>
      ))}

      <style jsx>{`
        .notification-container {
          position: fixed;
          top: 20px;
          right: 20px;
          z-index: 9999;
          max-width: 400px;
          display: flex;
          flex-direction: column;
          gap: 0.5rem;
        }

        .notification {
          padding: 1rem;
          border-radius: 4px;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
          animation: slideIn 0.3s ease-out;
          max-height: 200px;
          overflow-y: auto;
        }

        .notification-content {
          display: flex;
          flex-direction: column;
          gap: 0.5rem;
        }

        .notification-header {
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          gap: 0.5rem;
        }

        .notification-header strong {
          margin: 0;
          font-size: 0.95rem;
        }

        .notification-message {
          margin: 0;
          font-size: 0.9rem;
          line-height: 1.4;
        }

        .notification-action {
          margin-top: 0.5rem;
          font-size: 0.85rem;
          text-decoration: none;
          font-weight: 500;
        }

        .notification-close {
          background: none;
          border: none;
          cursor: pointer;
          font-size: 1rem;
          padding: 0;
          margin: -4px -4px 0 0;
          opacity: 0.7;
          transition: opacity 0.2s ease;
        }

        .notification-close:hover {
          opacity: 1;
        }

        .notification-info {
          background-color: #e3f2fd;
          color: #1565c0;
          border: 1px solid #90caf9;
        }

        .notification-info .notification-action {
          color: #1565c0;
        }

        .notification-success {
          background-color: #e8f5e9;
          color: #2e7d32;
          border: 1px solid #81c784;
        }

        .notification-success .notification-action {
          color: #2e7d32;
        }

        .notification-warning {
          background-color: #fff3e0;
          color: #e65100;
          border: 1px solid #ffb74d;
        }

        .notification-warning .notification-action {
          color: #e65100;
        }

        .notification-error {
          background-color: #ffebee;
          color: #c62828;
          border: 1px solid #ef5350;
        }

        .notification-error .notification-action {
          color: #c62828;
        }

        @keyframes slideIn {
          from {
            transform: translateX(400px);
            opacity: 0;
          }
          to {
            transform: translateX(0);
            opacity: 1;
          }
        }

        @media (max-width: 768px) {
          .notification-container {
            top: 10px;
            right: 10px;
            left: 10px;
            max-width: none;
          }

          .notification {
            margin: 0;
          }
        }
      `}</style>
    </div>
  );
}

export default NotificationContainer;
