import { useState, useEffect, useRef } from "react";
import { getTask, startTask, respondToTask } from "../api/tasks";
import type { Task, TaskStatus } from "../api/tasks";


const POLL_INTERVAL = 2000;

interface UseTaskReturn {
  task: Task | null;
  status: TaskStatus | null;
  loading: boolean;
  error: string | null;
  submit: (taskInput: string) => Promise<void>;
  respond: (response: string) => Promise<void>;
}

export const useTask = (): UseTaskReturn => {
  const [task, setTask] = useState<Task | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const taskIdRef = useRef<string | null>(null);

  const stopPolling = () => {
    if (pollRef.current) {
      clearInterval(pollRef.current);
      pollRef.current = null;
    }
  };

  const startPolling = (task_id: string) => {
    stopPolling();
    pollRef.current = setInterval(async () => {
      try {
        const updated = await getTask(task_id);
        setTask(updated);
        if (updated.status === "completed" || updated.status === "failed") {
          stopPolling();
        }
      } catch {
        setError("Failed to poll task status.");
        stopPolling();
      }
    }, POLL_INTERVAL);
  };

  const submit = async (taskInput: string) => {
    setLoading(true);
    setError(null);
    setTask(null);
    try {
      const { task_id } = await startTask(taskInput);
      taskIdRef.current = task_id;
      const initial = await getTask(task_id);
      setTask(initial);
      startPolling(task_id);
    } catch {
      setError("Failed to start task.");
    } finally {
      setLoading(false);
    }
  };

  const respond = async (response: string) => {
    if (!taskIdRef.current) return;
    try {
      await respondToTask(taskIdRef.current, response);
    } catch {
      setError("Failed to submit response.");
    }
  };

  useEffect(() => () => stopPolling(), []);

  return { task, status: task?.status ?? null, loading, error, submit, respond };
};