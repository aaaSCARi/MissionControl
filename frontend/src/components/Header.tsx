export const Header = () => (
  <header className="border-b border-gray-800 px-4 sm:px-8 py-4 flex items-center justify-between">
    <div className="flex items-center gap-3">
      <div className="w-2 h-2 rounded-full bg-blue-500 shadow-[0_0_8px_#3b82f6] animate-pulse" />
      <span className="font-mono text-xs sm:text-sm tracking-widest text-gray-400 uppercase">
        Browser Agent
      </span>
    </div>
    <div className="flex items-center gap-2">
      <div className="w-2 h-2 rounded-full bg-emerald-500 shadow-[0_0_6px_#10b981]" />
      <span className="font-mono text-xs text-gray-600 tracking-wider hidden sm:block">SYSTEM ONLINE</span>
    </div>
  </header>
);