import { useState } from "react";

interface Props {
  onSubmit: (task: string) => void;
  loading: boolean;
}

export const TaskInput = ({ onSubmit, loading }: Props) => {
  const [value, setValue] = useState("");

  const handleSubmit = () => {
    if (!value.trim() || loading) return;
    onSubmit(value.trim());
    setValue("");
  };

  return (
    <div className="flex flex-col sm:flex-row gap-3">
      <input
        type="text"
        value={value}
        onChange={e => setValue(e.target.value)}
        onKeyDown={e => { if (e.key === "Enter") handleSubmit(); }}
        placeholder="e.g. go to linkedin.com and send a message..."
        disabled={loading}
        className="flex-1 bg-black border border-gray-800 rounded-lg px-4 py-3 text-gray-200 font-mono text-sm outline-none focus:border-blue-600 disabled:opacity-50 transition-colors placeholder:text-gray-700"
      />
      <button
        onClick={handleSubmit}
        disabled={loading || !value.trim()}
        className="bg-blue-600 hover:bg-blue-500 disabled:bg-gray-800 disabled:text-gray-600 text-white font-mono text-xs font-bold tracking-widest px-6 py-3 rounded-lg transition-colors cursor-pointer disabled:cursor-not-allowed whitespace-nowrap"
      >
        {loading ? "LAUNCHING..." : "RUN AGENT →"}
      </button>
    </div>
  );
};