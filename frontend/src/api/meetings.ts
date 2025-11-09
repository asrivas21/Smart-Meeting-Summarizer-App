/**
 * API functions for meeting operations.
 */
import apiClient from "./client";
import { Meeting, MeetingDetail, Task, TaskUpdate, EmailExport } from "../types";

export const meetingsApi = {
  /**
   * Create a new meeting with audio upload.
   */
  createMeeting: async (
    title: string,
    participants: string | null,
    audioFile: File
  ): Promise<Meeting> => {
    const formData = new FormData();
    formData.append("title", title);
    if (participants) {
      formData.append("participants", participants);
    }
    formData.append("audio_file", audioFile);

    const response = await apiClient.post<Meeting>("/api/meetings", formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });

    return response.data;
  },

  /**
   * Get list of meetings.
   */
  getMeetings: async (): Promise<Meeting[]> => {
    const response = await apiClient.get<Meeting[]>("/api/meetings");
    return response.data;
  },

  /**
   * Get meeting details.
   */
  getMeeting: async (id: number): Promise<MeetingDetail> => {
    const response = await apiClient.get<MeetingDetail>(`/api/meetings/${id}`);
    return response.data;
  },

  /**
   * Get meeting tasks.
   */
  getMeetingTasks: async (id: number): Promise<Task[]> => {
    const response = await apiClient.get<Task[]>(`/api/meetings/${id}/tasks`);
    return response.data;
  },

  /**
   * Get email export.
   */
  getEmailExport: async (id: number): Promise<EmailExport> => {
    const response = await apiClient.get<EmailExport>(
      `/api/meetings/${id}/export/email`
    );
    return response.data;
  },

  /**
   * Get meeting transcript.
   */
  getTranscript: async (id: number): Promise<{ text: string; segments: any[] }> => {
    const response = await apiClient.get<{ text: string; segments: any[] }>(
      `/api/meetings/${id}/transcript`
    );
    return response.data;
  },

  /**
   * Download CSV export.
   */
  downloadCSV: async (id: number): Promise<void> => {
    const response = await apiClient.get(`/api/meetings/${id}/export/csv`, {
      responseType: "blob",
    });

    const blob = new Blob([response.data], { type: "text/csv" });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `meeting_${id}_tasks.csv`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
  },
};

