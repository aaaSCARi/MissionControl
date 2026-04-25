import { StatusBadge } from "./StatusBadge";
import { LogFeed } from "./LogFeed";
import { ResultPanel } from "./ResultPanel";
import type { Task } from "../api/tasks";

export const AgentPanel = ({ task }: { task: Task | null }) => (
  <div className="bg-gray-950 border border-gray-800 rounded-xl p-5 sm:p-6 flex flex-col gap-5">
    <div className="flex items-center justify-between">
      <span className="font-mono text-xs text-gray-600 tracking-widest">AGENT STATUS</span>
      <StatusBadge status={task?.status ?? null} />
    </div>

    {task && (
      <div className="font-mono text-xs border border-gray-800 rounded px-3 py-2 bg-black overflow-hidden">
        <span className="text-gray-700 mr-2">TASK_ID</span>
        <span className="text-gray-500 break-all">{task.task_id}</span>
      </div>
    )}

    <div>
      <p className="font-mono text-xs text-gray-600 tracking-widest mb-2">LOGS</p>
      <LogFeed logs={task?.logs ?? []} />
    </div>

    <ResultPanel result={task?.result ?? null} status={task?.status ?? null} />
  </div>
);