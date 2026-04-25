import { Header } from "./components/Header";
import { TaskInput } from "./components/TaskInput";
import { AgentPanel } from "./components/AgentPanel";
import { RespondModal } from "./components/RespondModal";
import { useTask } from "./hooks/useTask";

export default function App() {
  const { task, status, loading, error, submit, respond } = useTask();

  return (
    <div className="min-h-screen bg-gray-950 text-white flex flex-col">
      <Header />

      <main className="flex-1 w-full max-w-3xl mx-auto px-4 sm:px-6 py-8 sm:py-12 flex flex-col gap-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-semibold text-white mb-2 tracking-tight">
            Mission Control
          </h1>
          <p className="text-gray-500 text-sm font-mono leading-relaxed">
            Dispatch a task. The agent browses autonomously —{" "}
            <span className="text-amber-500">and calls you when it's stuck.</span>
          </p>
        </div>

        <TaskInput onSubmit={submit} loading={loading} />

        {error && (
          <div className="font-mono text-xs text-red-400 border border-red-900 bg-red-950/20 rounded-lg px-4 py-3">
            ❌ {error}
          </div>
        )}

        <AgentPanel task={task} />

        <RespondModal
          reason={status === "stuck" ? task?.stuck_reason ?? null : null}
          onSubmit={respond}
        />
      </main>

      <footer className="border-t border-gray-800 px-4 sm:px-8 py-4 flex items-center justify-between">
        <span className="font-mono text-xs text-gray-700">Made with ❤️ for Agentic AI Course</span>
        <span className="font-mono text-xs text-gray-700">Hamza × Arslaan</span>
      </footer>
    </div>
  );
}