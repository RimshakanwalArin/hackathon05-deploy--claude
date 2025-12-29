// [T007] Dapr Service Invocation Client
// Frontend API client for communicating with backend services via Dapr

import axios, { AxiosInstance, AxiosError } from 'axios';
import {
  Task,
  TaskCreateRequest,
  TaskUpdateRequest,
  TaskListResponse,
  Reminder,
  ReminderCreateRequest,
  ErrorResponse,
  TaskFilterParams,
} from '@/types';

interface DaprConfig {
  httpPort: number;
  taskServiceId: string;
  notificationServiceId: string;
  auditServiceId: string;
  timeout: number;
}

class DaprApiClient {
  private client: AxiosInstance;
  private config: DaprConfig;

  constructor(config?: Partial<DaprConfig>) {
    this.config = {
      httpPort: parseInt(process.env.NEXT_PUBLIC_DAPR_HTTP_PORT || '3500'),
      taskServiceId: process.env.NEXT_PUBLIC_DAPR_TASK_SERVICE_ID || 'task-service',
      notificationServiceId:
        process.env.NEXT_PUBLIC_DAPR_NOTIFICATION_SERVICE_ID || 'notification-service',
      auditServiceId: process.env.NEXT_PUBLIC_DAPR_AUDIT_SERVICE_ID || 'audit-service',
      timeout: 10000,
      ...config,
    };

    // Use local API URL for development (rewrites to Dapr)
    const baseURL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:3000';

    this.client = axios.create({
      baseURL,
      timeout: this.config.timeout,
      headers: {
        'Content-Type': 'application/json',
        'X-Request-ID': this.generateRequestId(),
      },
    });

    // Add error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError<ErrorResponse>) => {
        console.error('API Error:', error.response?.data || error.message);
        return Promise.reject(error);
      }
    );
  }

  private generateRequestId(): string {
    return `req-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
  }

  // ============================================================================
  // Task Service Methods
  // ============================================================================

  async createTask(data: TaskCreateRequest): Promise<Task> {
    const response = await this.client.post<Task>('/tasks', data);
    return response.data;
  }

  async listTasks(params?: TaskFilterParams): Promise<TaskListResponse> {
    const response = await this.client.get<TaskListResponse>('/tasks', { params });
    return response.data;
  }

  async getTask(taskId: string): Promise<Task> {
    const response = await this.client.get<Task>(`/tasks/${taskId}`);
    return response.data;
  }

  async updateTask(taskId: string, data: TaskUpdateRequest): Promise<Task> {
    const response = await this.client.put<Task>(`/tasks/${taskId}`, data);
    return response.data;
  }

  async deleteTask(taskId: string): Promise<void> {
    await this.client.delete(`/tasks/${taskId}`);
  }

  async completeTask(taskId: string): Promise<Task> {
    const response = await this.client.post<Task>(`/tasks/${taskId}/complete`, {});
    return response.data;
  }

  // ============================================================================
  // Reminder Service Methods (implemented in Phase 3)
  // ============================================================================

  async createReminder(data: ReminderCreateRequest): Promise<Reminder> {
    throw new Error('Reminders implemented in Phase 3');
  }

  async listReminders(taskId?: string): Promise<Reminder[]> {
    throw new Error('Reminders implemented in Phase 3');
  }

  async getReminder(reminderId: string): Promise<Reminder> {
    throw new Error('Reminders implemented in Phase 3');
  }

  async acknowledgeReminder(reminderId: string): Promise<Reminder> {
    throw new Error('Reminders implemented in Phase 3');
  }

  // ============================================================================
  // Audit Service Methods (implemented in Phase 3)
  // ============================================================================

  async getTaskHistory(taskId: string): Promise<any[]> {
    throw new Error('Audit history implemented in Phase 3');
  }

  async searchAuditLog(query: string): Promise<any[]> {
    throw new Error('Audit search implemented in Phase 3');
  }

  async exportAuditLog(format: 'json' | 'csv'): Promise<Blob> {
    throw new Error('Audit export implemented in Phase 3');
  }
}

// Export singleton instance
export const daprApiClient = new DaprApiClient();

export default DaprApiClient;
