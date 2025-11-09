/**
 * API functions for task operations.
 */
import apiClient from "./client";
import { Task, TaskUpdate } from "../types";

export const tasksApi = {
  /**
   * Update a task.
   */
  updateTask: async (id: number, update: TaskUpdate): Promise<Task> => {
    const response = await apiClient.patch<Task>(`/api/tasks/${id}`, update);
    return response.data;
  },
};

