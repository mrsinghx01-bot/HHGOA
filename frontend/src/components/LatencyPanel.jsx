import { Clock, Shield, ShieldCheck, ShieldX } from 'lucide-react';

export default function LatencyPanel({ latency, guardrails }) {
  if (!latency) return null;

  const stages = [
    { key: 'stt_ms', label: 'Speech-to-Text', color: 'text-purple-400' },
    { key: 'retrieval_ms', label: 'Retrieval', color: 'text-cyan-400' },
    { key: 'generation_ms', label: 'Generation', color: 'text-blue-400' },
    { key: 'guardrail_ms', label: 'Guardrails', color: 'text-yellow-400' },
    { key: 'total_ms', label: 'Total', color: 'text-emerald-400' },
  ];

  const maxMs = Math.max(...Object.values(latency).filter(v => v > 0), 1);

  return (
    <div className="glass-card p-5">
      <h3 className="text-sm font-semibold text-white mb-3 flex items-center gap-2">
        <Clock size={16} className="text-vox-accent" /> Pipeline Latency
      </h3>

      <div className="space-y-2.5">
        {stages.map(({ key, label, color }) => {
          const val = latency[key] || 0;
          if (key === 'stt_ms' && val === 0) return null;
          const pct = Math.max((val / maxMs) * 100, 2);
          return (
            <div key={key}>
              <div className="flex justify-between text-xs mb-1">
                <span className="text-gray-400">{label}</span>
                <span className={`font-mono ${color}`}>{val.toFixed(1)}ms</span>
              </div>
              <div className="w-full h-1.5 bg-vox-bg/60 rounded-full overflow-hidden">
                <div className={`h-full rounded-full transition-all duration-500 ${
                  key === 'total_ms' ? 'bg-gradient-to-r from-cyan-500 to-purple-500' : 'bg-current ' + color
                }`} style={{ width: `${pct}%` }} />
              </div>
            </div>
          );
        })}
      </div>

      {guardrails && (
        <div className="mt-4 pt-3 border-t border-vox-border">
          <h4 className="text-xs font-semibold text-gray-400 mb-2 flex items-center gap-1">
            <Shield size={12} /> Guardrail Status
          </h4>
          <div className="flex gap-3">
            <GuardBadge ok={guardrails.safe} label="Safe" />
            <GuardBadge ok={guardrails.relevant} label="Relevant" />
            <GuardBadge ok={guardrails.grounded} label="Grounded" />
          </div>
        </div>
      )}
    </div>
  );
}

function GuardBadge({ ok, label }) {
  return (
    <span className={`flex items-center gap-1 text-xs px-2 py-1 rounded-md ${
      ok ? 'bg-emerald-500/10 text-emerald-400' : 'bg-red-500/10 text-red-400'
    }`}>
      {ok ? <ShieldCheck size={12} /> : <ShieldX size={12} />}
      {label}
    </span>
  );
}
