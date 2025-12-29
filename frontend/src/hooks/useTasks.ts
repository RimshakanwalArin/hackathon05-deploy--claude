// [T007] useTasks Hook
// Custom React hook for task management state and operations

import { useState, useCallback, useEffect } from 'react';
import { daprApiClient } from '@/api/client';
import {
  Task,
  TaskCreateRequest,
  TaskUpdateRequest,
  TaskListResponse,
  TaskFilterParams,
  ErrorResponse,
} from '@/types';

interface UseTasksReturn {
  tasks: Task[];
  loading: boolean;
  error: ErrorResponse | null;
  total: number;

  // Operations
  fetchTasks: (params?: TaskFilterParams) => Promise<void>;
  createTask: (data: TaskCreateRequest) => Promise<Task | null>;
  updateTask: (taskId: string, data: TaskUpdateRequest) => Promise<Task | null>;
  deleteTask: (taskId: string) => Promise<void>;
  completeTask: (taskId: string) => Promise<Task | null>;
  getTask: (taskId: string) => Promise<Task | null>;

  // Helpers
  clearError: () => void;
  reset: () => void;
}

export function useTasks(): UseTasksReturn {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<ErrorResponse | null>(null);
  const [total, setTotal] = useState(0);

  // Fetch tasks
  const fetchTasks = useCallback(async (params?: TaskFilterParams) => {
    setLoading(true);
    setError(null);

    try {
      const response = await daprApiClient.listTasks(params);
      setTasks(response.items);
      setTotal(response.total);
    } catch (err: any) {
      setError(
        err.response?.data || {
          error: 'fetch_error',
          message: 'Failed to fetch tasks',
          timestamp: new Date().toISOString(),
        }
      );
      setTasks([]);
    } finally {
      setLoading(false);
    }
  }, []);

  // Create task
  const createTaskHandler = useCallback(async (data: TaskCreateRequest) => {
    setError(null);

    try {
      const newTask = await daprApiClient.createTask(data);
      setTasks((prev) => [newTask, ...prev]);
      return newTask;
    } catch (err: any) {
      setError(
        err.response?.data || {
          error: 'create_error',
          message: 'Failed to create task',
          timestamp: new Date().toISOString(),
        }
      );
      return null;
    }
  }, []);

  // Update task
  const updateTaskHandler = useCallback(async (taskId: string, data: TaskUpdateRequest) => {
    setError(null);

    try {
      const updated = await daprApiClient.updateTask(taskId, data);
      setTasks((prev) => prev.map((t) => (t.id === taskId ? updated : t)));
      return updated;
    } catch (err: any) {
      setError(
        err.response?.data || {
          error: 'update_error',
          message: 'Failed to update task',
          timestamp: new Date().toISOString(),
        }
      );
      return null;
    }
  }, []);

  // Delete task
  const deleteTaskHandler = useCallback(async (taskId: string) => {
    setError(null);

    try {
      await daprApiClient.deleteTask(taskId);
      setTasks((prev) => prev.filter((t) => t.id !== taskId));
    } catch (err: any) {
      setError(
        err.response?.data || {
          error: 'delete_error',
          message: 'Failed to delete task',
          timestamp: new Date().toISOString(),
        }
      );
    }
  }, []);

  // Complete task
  const completeTaskHandler = useCallback(async (taskId: string) => {
    setError(null);

    try {
      const updated = await daprApiClient.completeTask(taskId);
      setTasks((prev) => prev.map((t) => (t.id === taskId ? updated : t)));
      return updated;
    } catch (err: any) {
      setError(
        err.response?.data || {
          error: 'complete_error',
          message: 'Failed to complete task',
          timestamp: new Date().toISOString(),
        }
      );
      return null;
    }
  }, []);

  // Get single task
  const getTaskHandler = useCallback(async (taskId: string) => {
    setError(null);

    try {
      return await daprApiClient.getTask(taskId);
    } catch (err: any) {
      setError(
        err.response?.data || {
          error: 'fetch_error',
          message: 'Failed to fetch task',
          timestamp: new Date().toISOString(),
        }
      );
      return null;
    }
  }, []);

  // Clear error
  const clearError = useCallback(() => {
    setError(null);
  }, []);

  // Reset state
  const reset = useCallback(() => {
    setTasks([]);
    setLoading(false);
    setError(null);
    setTotal(0);
  }, []);

  return {
    tasks,
    loading,
    error,
    total,
    fetchTasks,
    createTask: createTaskHandler,
    updateTask: updateTaskHandler,
    deleteTask: deleteTaskHandler,
    completeTask: completeTaskHandler,
    getTask: getTaskHandler,
    clearError,
    reset,
  };
}
