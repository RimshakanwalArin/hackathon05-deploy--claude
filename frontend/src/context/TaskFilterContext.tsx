// [T024] Task Filter Context
// Manages task filtering and sorting state globally

import React, { createContext, useContext, useState, useCallback, ReactNode } from 'react';
import { TaskFilterState, TaskStatus, TaskPriority } from '@/types';

interface TaskFilterContextType {
  filterState: TaskFilterState;
  setStatus: (status: TaskStatus | null) => void;
  setPriority: (priority: TaskPriority | null) => void;
  setSearch: (search: string) => void;
  setTags: (tags: string[]) => void;
  setSortBy: (sortBy: TaskFilterState['sortBy']) => void;
  setSortOrder: (sortOrder: TaskFilterState['sortOrder']) => void;
  setPagination: (offset: number, limit: number) => void;
  resetFilters: () => void;
}

const defaultFilterState: TaskFilterState = {
  status: null,
  priority: null,
  search: '',
  tags: [],
  sortBy: 'created_at',
  sortOrder: 'desc',
  offset: 0,
  limit: 20,
};

const TaskFilterContext = createContext<TaskFilterContextType | undefined>(undefined);

interface TaskFilterProviderProps {
  children: ReactNode;
}

export function TaskFilterProvider({ children }: TaskFilterProviderProps) {
  const [filterState, setFilterState] = useState<TaskFilterState>(defaultFilterState);

  const setStatus = useCallback((status: TaskStatus | null) => {
    setFilterState((prev) => ({ ...prev, status, offset: 0 }));
  }, []);

  const setPriority = useCallback((priority: TaskPriority | null) => {
    setFilterState((prev) => ({ ...prev, priority, offset: 0 }));
  }, []);

  const setSearch = useCallback((search: string) => {
    setFilterState((prev) => ({ ...prev, search, offset: 0 }));
  }, []);

  const setTags = useCallback((tags: string[]) => {
    setFilterState((prev) => ({ ...prev, tags, offset: 0 }));
  }, []);

  const setSortBy = useCallback((sortBy: TaskFilterState['sortBy']) => {
    setFilterState((prev) => ({ ...prev, sortBy }));
  }, []);

  const setSortOrder = useCallback((sortOrder: TaskFilterState['sortOrder']) => {
    setFilterState((prev) => ({ ...prev, sortOrder }));
  }, []);

  const setPagination = useCallback((offset: number, limit: number) => {
    setFilterState((prev) => ({ ...prev, offset, limit }));
  }, []);

  const resetFilters = useCallback(() => {
    setFilterState(defaultFilterState);
  }, []);

  const value: TaskFilterContextType = {
    filterState,
    setStatus,
    setPriority,
    setSearch,
    setTags,
    setSortBy,
    setSortOrder,
    setPagination,
    resetFilters,
  };

  return (
    <TaskFilterContext.Provider value={value}>
      {children}
    </TaskFilterContext.Provider>
  );
}

export function useTaskFilter(): TaskFilterContextType {
  const context = useContext(TaskFilterContext);
  if (!context) {
    throw new Error('useTaskFilter must be used within a TaskFilterProvider');
  }
  return context;
}
