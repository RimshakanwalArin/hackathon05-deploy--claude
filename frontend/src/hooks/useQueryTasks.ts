// [T025] useQueryTasks Hook
// React Query hook for fetching tasks with caching and synchronization

import { useQuery, useQueryClient } from '@tanstack/react-query';
import { daprApiClient } from '@/api/client';
import { Task, TaskListResponse, TaskFilterParams } from '@/types';

const TASKS_QUERY_KEY = 'tasks';

interface UseQueryTasksOptions {
  params?: TaskFilterParams;
  enabled?: boolean;
}

export function useQueryTasks(options: UseQueryTasksOptions = {}) {
  const { params, enabled = true } = options;
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: [TASKS_QUERY_KEY, params],
    queryFn: async () => {
      return await daprApiClient.listTasks(params);
    },
    enabled,
    staleTime: 1000 * 60 * 5, // 5 minutes
  });

  // Helper to refetch tasks
  const refetchTasks = async () => {
    return await queryClient.refetchQueries({
      queryKey: [TASKS_QUERY_KEY],
    });
  };

  // Helper to invalidate task cache
  const invalidateTasks = () => {
    queryClient.invalidateQueries({
      queryKey: [TASKS_QUERY_KEY],
    });
  };

  return {
    ...query,
    data: query.data,
    isLoading: query.isPending,
    refetchTasks,
    invalidateTasks,
  };
}

export function useTask(taskId: string, enabled = true) {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: [TASKS_QUERY_KEY, taskId],
    queryFn: async () => {
      return await daprApiClient.getTask(taskId);
    },
    enabled,
    staleTime: 1000 * 60 * 5, // 5 minutes
  });

  // Helper to update cached task
  const updateCachedTask = (updatedTask: Task) => {
    queryClient.setQueryData([TASKS_QUERY_KEY, taskId], updatedTask);
  };

  // Helper to invalidate specific task cache
  const invalidateTask = () => {
    queryClient.invalidateQueries({
      queryKey: [TASKS_QUERY_KEY, taskId],
    });
  };

  return {
    ...query,
    data: query.data,
    isLoading: query.isPending,
    updateCachedTask,
    invalidateTask,
  };
}
