// [T025] useTaskMutations Hook
// React Query mutations for task CRUD operations

import { useMutation, useQueryClient } from '@tanstack/react-query';
import { daprApiClient } from '@/api/client';
import { Task, TaskCreateRequest, TaskUpdateRequest } from '@/types';

const TASKS_QUERY_KEY = 'tasks';

export function useTaskMutations() {
  const queryClient = useQueryClient();

  // Create task mutation
  const createTaskMutation = useMutation({
    mutationFn: async (data: TaskCreateRequest) => {
      return await daprApiClient.createTask(data);
    },
    onSuccess: (newTask) => {
      // Invalidate all tasks queries
      queryClient.invalidateQueries({ queryKey: [TASKS_QUERY_KEY] });
      // Optionally add to cache
      queryClient.setQueryData([TASKS_QUERY_KEY, newTask.id], newTask);
    },
  });

  // Update task mutation
  const updateTaskMutation = useMutation({
    mutationFn: async ({
      taskId,
      data,
    }: {
      taskId: string;
      data: TaskUpdateRequest;
    }) => {
      return await daprApiClient.updateTask(taskId, data);
    },
    onSuccess: (updatedTask) => {
      // Update cache for this specific task
      queryClient.setQueryData([TASKS_QUERY_KEY, updatedTask.id], updatedTask);
      // Invalidate all tasks queries to sync
      queryClient.invalidateQueries({ queryKey: [TASKS_QUERY_KEY] });
    },
  });

  // Delete task mutation
  const deleteTaskMutation = useMutation({
    mutationFn: async (taskId: string) => {
      await daprApiClient.deleteTask(taskId);
    },
    onSuccess: () => {
      // Invalidate all tasks queries
      queryClient.invalidateQueries({ queryKey: [TASKS_QUERY_KEY] });
    },
  });

  // Complete task mutation
  const completeTaskMutation = useMutation({
    mutationFn: async (taskId: string) => {
      return await daprApiClient.completeTask(taskId);
    },
    onSuccess: (completedTask) => {
      // Update cache
      queryClient.setQueryData([TASKS_QUERY_KEY, completedTask.id], completedTask);
      // Invalidate all tasks queries
      queryClient.invalidateQueries({ queryKey: [TASKS_QUERY_KEY] });
    },
  });

  return {
    createTask: createTaskMutation,
    updateTask: updateTaskMutation,
    deleteTask: deleteTaskMutation,
    completeTask: completeTaskMutation,
    isLoading:
      createTaskMutation.isPending ||
      updateTaskMutation.isPending ||
      deleteTaskMutation.isPending ||
      completeTaskMutation.isPending,
  };
}
