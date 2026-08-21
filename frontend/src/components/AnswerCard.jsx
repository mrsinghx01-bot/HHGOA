import { CheckCircle, AlertTriangle, XCircle, Bot } from 'lucide-react';

export default function AnswerCard({ result }) {
  if (!result) return null;

  const { answer, guardrails, retrieval_confidence, provider, model } = result;
  const allPassed = guardrails?.safe && guardrails?.grounded && guardrails?.relevant;

  return (
    <div className="glass-card p-6">
      <div className="flex items-start gap-3 mb-4">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-cyan-500/20 to-purple-500/20 flex items-center justify-center flex-shrink-0 mt-0.5">
          <Bot size={18} className="text-vox-accent" />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-2 flex-wrap">
            <h3 className="text-sm font-semibold text-white">VoxRAG Answer</h3>
            {allPassed ? (
              <span className="flex items-center gap-1 px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 text-xs">
                <CheckCircle size={12} /> Grounded
              </span>
            ) : guardrails?.safe === false ? (
              <span className="flex items-center gap-1 px-2 py-0.5 rounded-full bg-red-500/10 text-red-400 text-xs">
                <XCircle size={12} /> Blocked
              </span>
            ) : (
              <span className="flex items-center gap-1 px-2 py-0.5 rounded-full bg-yellow-500/10 text-yellow-400 text-xs">
                <AlertTriangle size={12} /> Low Confidence
              </span>
            )}
          </div>
          <p className="text-gray-200 text-sm leading-relaxed whitespace-pre-wrap">{answer}</p>
        </div>
      </div>

      <div className="flex flex-wrap gap-3 mt-4 pt-3 border-t border-vox-border text-xs text-gray-500">
        {retrieval_confidence > 0 && (
          <span>Retrieval confidence: <span className="text-gray-300">{(retrieval_confidence * 100).toFixed(1)}%</span></span>
        )}
        {provider && <span>Provider: <span className="text-gray-300">{provider}</span></span>}
        {model && <span>Model: <span className="text-gray-300">{model}</span></span>}
        {result.latency?.total_ms > 0 && (
          <span>Total: <span className="text-vox-accent">{result.latency.total_ms.toFixed(0)}ms</span></span>
        )}
      </div>
    </div>
  );
}
