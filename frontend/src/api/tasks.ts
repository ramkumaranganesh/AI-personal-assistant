/**
 * Task API client functions.
 */

import apiClient from './client';
import type {
  Task,
  TaskCreate,
  TaskUpdate,
  TaskListResponse,
  TaskFilters,
} from '../types/task';

/**
 * Create a new task.
 */
export const createTask = async (data: TaskCreate): Promise<Task> => {
  const response = await apiClient.post<Task>('/tasks', data);
  return response.data;
};

/**
 * Get paginated list of tasks with optional filters.
 */
export const getTasks = async (filters?: TaskFilters): Promise<TaskListResponse> => {
  const response = await apiClient.get<TaskListResponse>('/tasks', {
    params: filters,
  });
  return response.data;
};

/**
 * Get tasks for calendar view within a date range.
 */
export const getCalendarTasks = async (
  startDate: string,
  endDate: string
): Promise<Task[]> => {
  const response = await apiClient.get<Task[]>('/tasks/calendar', {
    params: {
      start_date: startDate,
      end_date: endDate,
    },
  });
  return response.data;
};

/**
 * Get a single task by ID.
 */
export const getTask = async (taskId: string): Promise<Task> => {
  const response = await apiClient.get<Task>(`/tasks/${taskId}`);
  return response.data;
};

/**
 * Update a task.
 */
export const updateTask = async (
  taskId: string,
  data: TaskUpdate
): Promise<Task> => {
  const response = await apiClient.put<Task>(`/tasks/${taskId}`, data);
  return response.data;
};

/**
 * Update only the status of a task.
 */
export const updateTaskStatus = async (
  taskId: string,
  status: string
): Promise<Task> => {
  const response = await apiClient.patch<Task>(`/tasks/${taskId}/status`, {
    status,
  });
  return response.data;
};

/**
 * Delete a task.
 */
export const deleteTask = async (taskId: string): Promise<void> => {
  await apiClient.delete(`/tasks/${taskId}`);
};
