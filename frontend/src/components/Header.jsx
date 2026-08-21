import { Mic, Activity, BarChart3 } from 'lucide-react';

export default function Header({ status, page, setPage }) {
  const indexReady = status?.index_ready;
  const llmOk = status?.llm_configured;
  const sttOk = status?.stt_configured;

  return (
    <header className="border-b border-vox-border bg-vox-card/50 backdrop-blur-md sticky top-0 z-50">
      <div className="max-w-5xl mx-auto px-4 py-3 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-cyan-500 to-purple-600 flex items-center justify-center">
            <Mic size={18} className="text-white" />
          </div>
          <div>
            <h1 className="text-lg font-bold gradient-text">VoxRAG</h1>
            <p className="text-[10px] text-gray-500 -mt-0.5">Voice-Enabled RAG System</p>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <div className="hidden sm:flex items-center gap-3 text-xs">
            <StatusDot ok={indexReady} label="Index" />
            <StatusDot ok={llmOk} label="LLM" />
            <StatusDot ok={sttOk} label="STT" />
          </div>
          <nav className="flex gap-1">
            <button onClick={() => setPage('main')}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium transition ${page === 'main' ? 'bg-vox-accent/20 text-vox-accent' : 'text-gray-400 hover:text-white'}`}>
              <Activity size={14} className="inline mr-1" />Query
            </button>
            <button onClick={() => setPage('analytics')}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium transition ${page === 'analytics' ? 'bg-vox-accent/20 text-vox-accent' : 'text-gray-400 hover:text-white'}`}>
              <BarChart3 size={14} className="inline mr-1" />Analytics
            </button>
          </nav>
        </div>
      </div>
    </header>
  );
}

function StatusDot({ ok, label }) {
  return (
    <span className="flex items-center gap-1">
      <span className={`w-1.5 h-1.5 rounded-full ${ok ? 'bg-emerald-400' : 'bg-gray-600'}`} />
      <span className={ok ? 'text-gray-300' : 'text-gray-600'}>{label}</span>
    </span>
  );
}
