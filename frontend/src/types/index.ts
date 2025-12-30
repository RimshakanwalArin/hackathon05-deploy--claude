// [T007] Shared TypeScript Types
// Frontend type definitions for tasks, reminders, and events

export enum TaskStatus {
  New = 'New',
  InProgress = 'In Progress',
  Complete = 'Complete',
  Archived = 'Archived',
}

export enum TaskPriority {
  Low = 'Low',
  Medium = 'Medium',
  High = 'High',
}

export enum ReminderStatus {
  Pending = 'pending',
  Sent = 'sent',
  Acknowledged = 'acknowledged',
  Failed = 'failed',
}

export enum RecurrenceFrequency {
  Daily = 'daily',
  Weekly = 'weekly',
  Monthly = 'monthly',
  Yearly = 'yearly',
  Custom = 'custom',
}

// Task Models
export interface Task {
  id: string;
  user_id: string;
  title: string;
  description?: string;
  due_date?: string;
  priority: TaskPriority;
  status: TaskStatus;
  reminder_time?: string; // HH:MM format
  created_at: string;
  updated_at: string;
  deleted_at?: string;
  recurring_pattern_id?: string;
  parent_task_id?: string;
}

export interface TaskCreateRequest {
  title: string;
  description?: string;
  due_date?: string;
  priority?: TaskPriority;
  reminder_time?: string; // HH:MM format
}

export interface TaskUpdateRequest {
  title?: string;
  description?: string;
  due_date?: string;
  priority?: TaskPriority;
  reminder_time?: string; // HH:MM format
  status?: TaskStatus;
}

export interface TaskListResponse {
  items: Task[];
  total: number;
  offset: number;
  limit: number;
}

// Reminder Models
export interface Reminder {
  id: string;
  task_id: string;
  user_id: string;
  remind_at: string;
  due_at: string;
  status: ReminderStatus;
  retry_count: number;
  max_retries: number;
  created_at: string;
}

export interface ReminderCreateRequest {
  task_id: string;
  remind_at: string;
  due_at?: string;
}

// Event Models
export interface TaskEvent {
  id: string;
  task_id: string;
  event_type: string;
  event_data: Record<string, any>;
  timestamp: string;
  user_id: string;
  source: string;
}

// Error Response
export interface ErrorResponse {
  error: string;
  message: string;
  details?: Record<string, any>;
  timestamp: string;
  request_id?: string;
}

// API Response Types
export interface ApiResponse<T> {
  status: 'success' | 'error';
  data?: T;
  error?: ErrorResponse;
}

// Tag Models
export interface Tag {
  id: string;
  user_id: string;
  name: string;
  color?: string;
  created_at: string;
  updated_at: string;
}

export interface TagCreateRequest {
  name: string;
  color?: string;
}

export interface TaskWithTags extends Task {
  tags: Tag[];
}

// Query Parameters
export interface TaskFilterParams {
  status?: TaskStatus;
  priority?: TaskPriority;
  search?: string;
  tag?: string;
  sort_by?: 'created_at' | 'due_date' | 'priority' | 'updated_at';
  sort_order?: 'asc' | 'desc';
  offset?: number;
  limit?: number;
}

// User Context Types
export interface User {
  id: string;
  email: string;
  name: string;
  created_at: string;
  updated_at: string;
}

export interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: ErrorResponse | null;
}

// Notification Types
export interface Notification {
  id: string;
  user_id: string;
  type: 'info' | 'success' | 'warning' | 'error';
  title: string;
  message: string;
  read: boolean;
  created_at: string;
  action_url?: string;
}

// Task Filter State
export interface TaskFilterState {
  status: TaskStatus | null;
  priority: TaskPriority | null;
  search: string;
  tags: string[];
  sortBy: 'created_at' | 'due_date' | 'priority' | 'updated_at';
  sortOrder: 'asc' | 'desc';
  offset: number;
  limit: number;
}
