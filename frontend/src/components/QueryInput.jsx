import { Send } from 'lucide-react';

export default function QueryInput({ query, setQuery, onSubmit, disabled }) {
  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); onSubmit(); }
  };

  return (
    <div className="mt-6 flex gap-2">
      <input
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Or type your question here..."
        disabled={disabled}
        className="flex-1 bg-vox-bg/60 border border-vox-border rounded-lg px-4 py-3 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-vox-accent/50 transition disabled:opacity-50"
      />
      <button
        onClick={onSubmit}
        disabled={disabled || !query.trim()}
        className="px-5 py-3 rounded-lg bg-gradient-to-r from-cyan-500 to-purple-600 text-white text-sm font-medium hover:opacity-90 transition disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-2"
      >
        <Send size={16} /> Ask
      </button>
    </div>
  );
}
