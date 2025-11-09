/**
 * TypeScript type definitions for the application.
 */

export interface Meeting {
  id: number;
  user_id: number;
  title: string;
  created_at: string;
  duration_seconds: number | null;
  status: "queued" | "processing" | "completed" | "failed";
  participants: string | null;
}

export interface MeetingDetail extends Meeting {
  summary: string[] | null;
  decisions: string[] | null;
  tasks: Task[];
}

export interface Task {
  id: number;
  meeting_id: number;
  text: string;
  owner: string | null;
  due_date: string | null;
  status: "open" | "done";
  confidence: number;
  created_at: string;
  updated_at: string;
}

export interface TaskUpdate {
  text?: string;
  owner?: string | null;
  due_date?: string | null;
  status?: "open" | "done";
}

export interface EmailExport {
  subject: string;
  body: string;
}

