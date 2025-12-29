// [T024] Notification Context
// Manages global notifications/toasts

import React, { createContext, useContext, useState, useCallback, ReactNode } from 'react';
import { Notification } from '@/types';

export interface Toast extends Omit<Notification, 'id' | 'user_id' | 'read' | 'created_at'> {
  id?: string;
  duration?: number; // Auto-dismiss duration in milliseconds (0 = no auto-dismiss)
}

interface NotificationContextType {
  notifications: Notification[];
  addNotification: (toast: Toast) => string; // Returns notification ID
  removeNotification: (id: string) => void;
  clearNotifications: () => void;
}

const NotificationContext = createContext<NotificationContextType | undefined>(undefined);

interface NotificationProviderProps {
  children: ReactNode;
}

export function NotificationProvider({ children }: NotificationProviderProps) {
  const [notifications, setNotifications] = useState<Notification[]>([]);

  const addNotification = useCallback((toast: Toast): string => {
    const id = toast.id || `notification-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;

    const notification: Notification = {
      id,
      user_id: 'system', // System notifications don't have user_id
      type: toast.type,
      title: toast.title,
      message: toast.message,
      read: false,
      created_at: new Date().toISOString(),
      action_url: toast.action_url,
    };

    setNotifications((prev) => [...prev, notification]);

    // Auto-dismiss if duration is set
    if (toast.duration && toast.duration > 0) {
      const timeout = setTimeout(() => {
        removeNotification(id);
      }, toast.duration);

      return id;
    }

    return id;
  }, []);

  const removeNotification = useCallback((id: string) => {
    setNotifications((prev) => prev.filter((notif) => notif.id !== id));
  }, []);

  const clearNotifications = useCallback(() => {
    setNotifications([]);
  }, []);

  const value: NotificationContextType = {
    notifications,
    addNotification,
    removeNotification,
    clearNotifications,
  };

  return (
    <NotificationContext.Provider value={value}>
      {children}
    </NotificationContext.Provider>
  );
}

export function useNotifications(): NotificationContextType {
  const context = useContext(NotificationContext);
  if (!context) {
    throw new Error('useNotifications must be used within a NotificationProvider');
  }
  return context;
}
