import axios from "axios";

const API = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  headers: { "Content-Type": "application/json" },
});

export type TaskStatus = "pending" | "running" | "stuck" | "completed" | "failed";

export interface Task {
  task_id: string;
  status: TaskStatus;
  logs: string[];
  result: string | null;
  stuck_reason: string | null;
}

export const startTask = async (task: string): Promise<{ task_id: string; status: string }> => {
  const res = await API.post("/task", { task });
  return res.data;
};

export const getTask = async (task_id: string): Promise<Task> => {
  const res = await API.get(`/task/${task_id}`);
  return res.data;
};

export const respondToTask = async (task_id: string, response: string): Promise<{ ok: boolean }> => {
  const res = await API.post(`/task/${task_id}/respond`, { response });
  return res.data;
};