// [T024] Auth Context
// Manages user authentication state globally

import React, { createContext, useContext, useState, useCallback, ReactNode } from 'react';
import { User, AuthState, ErrorResponse } from '@/types';

interface AuthContextType extends AuthState {
  login: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  clearError: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

interface AuthProviderProps {
  children: ReactNode;
}

export function AuthProvider({ children }: AuthProviderProps) {
  const [authState, setAuthState] = useState<AuthState>({
    user: null,
    isAuthenticated: false,
    isLoading: false,
    error: null,
  });

  const login = useCallback(async (email: string, password: string) => {
    setAuthState((prev) => ({ ...prev, isLoading: true, error: null }));
    try {
      // TODO: Implement actual login API call
      // const response = await loginApi(email, password);
      // setAuthState((prev) => ({
      //   ...prev,
      //   user: response.user,
      //   isAuthenticated: true,
      //   isLoading: false,
      // }));
      throw new Error('Auth implemented in Phase 3');
    } catch (err: any) {
      setAuthState((prev) => ({
        ...prev,
        isLoading: false,
        error: err.response?.data || {
          error: 'auth_error',
          message: err.message,
          timestamp: new Date().toISOString(),
        },
      }));
      throw err;
    }
  }, []);

  const logout = useCallback(async () => {
    setAuthState({
      user: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,
    });
  }, []);

  const clearError = useCallback(() => {
    setAuthState((prev) => ({ ...prev, error: null }));
  }, []);

  const value: AuthContextType = {
    ...authState,
    login,
    logout,
    clearError,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextType {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
