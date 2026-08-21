import { FileText } from 'lucide-react';

export default function SourcesPanel({ sources }) {
  if (!sources || sources.length === 0) return null;

  return (
    <div className="glass-card p-5">
      <h3 className="text-sm font-semibold text-white mb-3 flex items-center gap-2">
        <FileText size={16} className="text-vox-accent" /> Retrieved Sources
      </h3>
      <div className="space-y-3 max-h-80 overflow-y-auto pr-1">
        {sources.map((s, i) => (
          <div key={i} className="p-3 rounded-lg bg-vox-bg/60 border border-vox-border">
            <div className="flex items-center justify-between mb-1.5">
              <span className="text-xs font-mono text-gray-500">Doc: {s.document_id}</span>
              <span className={`text-xs font-mono px-2 py-0.5 rounded-full ${
                s.similarity_score >= 0.5 ? 'bg-emerald-500/10 text-emerald-400' :
                s.similarity_score >= 0.3 ? 'bg-yellow-500/10 text-yellow-400' :
                'bg-gray-500/10 text-gray-400'
              }`}>
                {(s.similarity_score * 100).toFixed(1)}% match
              </span>
            </div>
            <p className="text-xs text-gray-300 leading-relaxed">{s.text}</p>
            {s.chunk_id && <p className="text-[10px] text-gray-600 mt-1">Chunk: {s.chunk_id}</p>}
          </div>
        ))}
      </div>
    </div>
  );
}
