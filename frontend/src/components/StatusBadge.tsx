export type Status = "pending" | "running" | "stuck" | "completed" | "failed" | null;

const CONFIG: Record<string, { label: string; dot: string; text: string; pulse: boolean }> = {
  pending:   { label: "PENDING",   dot: "bg-gray-500",    text: "text-gray-500",    pulse: false },
  running:   { label: "RUNNING",   dot: "bg-blue-500",    text: "text-blue-400",    pulse: true  },
  stuck:     { label: "STUCK",     dot: "bg-amber-500",   text: "text-amber-400",   pulse: true  },
  completed: { label: "COMPLETED", dot: "bg-emerald-500", text: "text-emerald-400", pulse: false },
  failed:    { label: "FAILED",    dot: "bg-red-500",     text: "text-red-400",     pulse: false },
};

export const StatusBadge = ({ status }: { status: Status }) => {
  if (!status) return null;
  const c = CONFIG[status];
  return (
    <div className="flex items-center gap-2">
      <div className={`w-2 h-2 rounded-full ${c.dot} ${c.pulse ? "animate-pulse" : ""}`} />
      <span className={`font-mono text-xs tracking-widest ${c.text}`}>{c.label}</span>
    </div>
  );
};