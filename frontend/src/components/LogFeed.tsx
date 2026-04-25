import { useEffect, useRef } from "react";

export const LogFeed = ({ logs }: { logs: string[] }) => {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [logs]);

  return (
    <div className="bg-black border border-gray-800 rounded-lg p-4 h-56 sm:h-72 overflow-y-auto font-mono text-xs sm:text-sm">
      {logs.length === 0 ? (
        <span className="text-gray-700">awaiting task...</span>
      ) : (
        logs.map((log, i) => (
          <div key={i} className={`mb-2 leading-relaxed break-words ${
            log.includes("❌") ? "text-red-400"
            : log.includes("⚠️") ? "text-amber-400"
            : log.includes("✅") ? "text-emerald-400"
            : log.includes("📞") ? "text-blue-400"
            : log.includes("💬") ? "text-purple-400"
            : "text-gray-400"
          }`}>
            <span className="text-gray-700 mr-2 select-none">
              {String(i + 1).padStart(2, "0")}
            </span>
            {log}
          </div>
        ))
      )}
      <div ref={bottomRef} />
    </div>
  );
};