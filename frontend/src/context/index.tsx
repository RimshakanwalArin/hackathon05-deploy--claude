// [T024] Context Providers
// Centralized context provider composition

import React, { ReactNode } from 'react';
import { QueryClientProvider, QueryClient } from '@tanstack/react-query';
import { AuthProvider } from './AuthContext';
import { NotificationProvider } from './NotificationContext';
import { TaskFilterProvider } from './TaskFilterContext';

// Create a client for React Query
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60 * 5, // 5 minutes
      gcTime: 1000 * 60 * 10, // 10 minutes (formerly cacheTime)
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

interface ContextProvidersProps {
  children: ReactNode;
}

/**
 * Root provider that composes all context providers
 * This should wrap the application in _app.tsx
 */
export function ContextProviders({ children }: ContextProvidersProps) {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <NotificationProvider>
          <TaskFilterProvider>
            {children}
          </TaskFilterProvider>
        </NotificationProvider>
      </AuthProvider>
    </QueryClientProvider>
  );
}

// Export individual providers for testing
export { AuthProvider, useAuth } from './AuthContext';
export { NotificationProvider, useNotifications } from './NotificationContext';
export { TaskFilterProvider, useTaskFilter } from './TaskFilterContext';
export { queryClient };
