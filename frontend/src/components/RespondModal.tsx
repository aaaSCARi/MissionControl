import { useState } from "react";

interface Props {
  reason: string | null;
  onSubmit: (response: string) => void;
}

export const RespondModal = ({ reason, onSubmit }: Props) => {
  const [value, setValue] = useState("");

  if (!reason) return null;

  const handleSubmit = () => {
    if (!value.trim()) return;
    onSubmit(value.trim());
    setValue("");
  };

  return (
    <div className="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center z-50 px-4">
      <div className="bg-gray-950 border border-amber-600 rounded-xl p-6 sm:p-8 w-full max-w-md shadow-[0_0_40px_rgba(245,158,11,0.15)]">
        <p className="font-mono text-xs tracking-widest text-amber-500 mb-2">⚠ AGENT BLOCKED</p>
        <h2 className="text-white text-lg font-semibold mb-2">Human Input Required</h2>
        <p className="font-mono text-xs text-gray-500 mb-6 break-words">
          reason: <span className="text-amber-400">{reason}</span>
        </p>
        <textarea
          value={value}
          onChange={e => setValue(e.target.value)}
          onKeyDown={e => { if (e.key === "Enter" && e.metaKey) handleSubmit(); }}
          placeholder="Type your response... (⌘ + Enter to submit)"
          rows={4}
          className="w-full bg-black border border-gray-800 rounded-lg p-3 text-gray-200 font-mono text-sm resize-none outline-none focus:border-amber-600 transition-colors mb-4"
        />
        <button
          onClick={handleSubmit}
          disabled={!value.trim()}
          className="w-full bg-amber-500 hover:bg-amber-400 disabled:bg-gray-800 disabled:text-gray-600 text-black font-mono text-xs font-bold tracking-widest py-3 rounded-lg transition-colors cursor-pointer disabled:cursor-not-allowed"
        >
          SUBMIT RESPONSE
        </button>
      </div>
    </div>
  );
};