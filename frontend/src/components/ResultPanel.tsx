interface Props {
  result: string | null;
  status: string | null;
}

export const ResultPanel = ({ result, status }: Props) => {
  if (status !== "completed" && status !== "failed") return null;
  const success = status === "completed";

  return (
    <div className={`rounded-lg p-5 border ${
      success ? "bg-emerald-950/20 border-emerald-800" : "bg-red-950/20 border-red-800"
    }`}>
      <p className={`font-mono text-xs tracking-widest mb-3 ${
        success ? "text-emerald-500" : "text-red-500"
      }`}>
        {success ? "▸ RESULT" : "▸ FAILED"}
      </p>
      <p className="text-gray-200 text-sm leading-relaxed">
        {result ?? "Task failed with no result."}
      </p>
    </div>
  );
};