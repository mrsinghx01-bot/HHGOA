import { useState, useEffect } from 'react';
import { getAnalytics } from '../services/api';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { ArrowLeft, Activity, Clock, Shield, TrendingUp } from 'lucide-react';

const COLORS = ['#06b6d4', '#8b5cf6', '#10b981', '#f59e0b', '#ef4444'];

export default function AnalyticsDashboard({ onBack }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getAnalytics()
      .then(setData)
      .catch(() => setData(null))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-center py-20 text-gray-500">Loading analytics...</div>;

  if (!data || data.total_queries === 0) {
    return (
      <div className="max-w-5xl mx-auto px-4 py-8">
        <button onClick={onBack} className="flex items-center gap-2 text-gray-400 hover:text-white text-sm mb-6 transition">
          <ArrowLeft size={16} /> Back to Query
        </button>
        <div className="glass-card p-12 text-center">
          <Activity size={48} className="mx-auto text-gray-600 mb-4" />
          <h3 className="text-lg font-semibold text-gray-300 mb-2">No Analytics Data Yet</h3>
          <p className="text-gray-500 text-sm">Run some queries or the benchmark script to generate analytics data.</p>
          <code className="block mt-3 text-xs text-vox-accent bg-vox-bg/60 p-2 rounded-lg">python scripts/benchmark.py</code>
        </div>
      </div>
    );
  }

  const { total_queries, successful_queries, failed_queries, guardrail_rejections, latency, benchmark } = data;

  // Prepare latency chart data
  const latencyChartData = [];
  if (latency) {
    for (const [stage, stats] of Object.entries(latency)) {
      if (stats && stats.p50 > 0) {
        latencyChartData.push({
          name: stage.replace('_ms', ''),
          P50: stats.p50,
          P70: stats.p70,
          P100: stats.p100,
          Avg: stats.avg,
        });
      }
    }
  }

  const pieData = [
    { name: 'Successful', value: successful_queries },
    { name: 'Failed', value: failed_queries },
    { name: 'Guardrail Blocked', value: guardrail_rejections },
  ].filter(d => d.value > 0);

  // Benchmark data
  const benchLatency = benchmark?.total_rag || benchmark?.retrieval || null;

  return (
    <div className="max-w-5xl mx-auto px-4 py-8 space-y-6">
      <button onClick={onBack} className="flex items-center gap-2 text-gray-400 hover:text-white text-sm transition">
        <ArrowLeft size={16} /> Back to Query
      </button>

      <h2 className="text-2xl font-bold gradient-text">Analytics Dashboard</h2>

      {/* Stats row */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <StatCard icon={<Activity size={18} />} label="Total Queries" value={total_queries} color="text-vox-accent" />
        <StatCard icon={<TrendingUp size={18} />} label="Successful" value={successful_queries} color="text-emerald-400" />
        <StatCard icon={<Shield size={18} />} label="Guardrail Blocked" value={guardrail_rejections} color="text-yellow-400" />
        <StatCard icon={<Clock size={18} />} label="Avg Total (ms)" value={latency?.total_ms?.avg?.toFixed(1) || '—'} color="text-purple-400" />
      </div>

      {/* Benchmark P50/P70/P100 */}
      {benchLatency && (
        <div className="glass-card p-5">
          <h3 className="text-sm font-semibold text-white mb-3">Benchmark Results (Total RAG Pipeline)</h3>
          <div className="grid grid-cols-3 sm:grid-cols-6 gap-3">
            {['p50', 'p70', 'p100', 'avg', 'min', 'max'].map(k => (
              <div key={k} className="text-center p-3 rounded-lg bg-vox-bg/60">
                <p className="text-[10px] text-gray-500 uppercase">{k}</p>
                <p className="text-lg font-bold text-vox-accent">{benchLatency[k]?.toFixed(1) || '—'}</p>
                <p className="text-[10px] text-gray-600">ms</p>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Latency by stage */}
        {latencyChartData.length > 0 && (
          <div className="glass-card p-5">
            <h3 className="text-sm font-semibold text-white mb-4">Latency by Pipeline Stage</h3>
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={latencyChartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="name" tick={{ fill: '#6b7280', fontSize: 11 }} />
                <YAxis tick={{ fill: '#6b7280', fontSize: 11 }} />
                <Tooltip contentStyle={{ background: '#111827', border: '1px solid #1e293b', borderRadius: 8, fontSize: 12 }} />
                <Bar dataKey="P50" fill="#06b6d4" radius={[4,4,0,0]} />
                <Bar dataKey="P70" fill="#8b5cf6" radius={[4,4,0,0]} />
                <Bar dataKey="P100" fill="#f59e0b" radius={[4,4,0,0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}

        {/* Query distribution */}
        {pieData.length > 0 && (
          <div className="glass-card p-5">
            <h3 className="text-sm font-semibold text-white mb-4">Query Distribution</h3>
            <ResponsiveContainer width="100%" height={250}>
              <PieChart>
                <Pie data={pieData} cx="50%" cy="50%" innerRadius={60} outerRadius={90} paddingAngle={4} dataKey="value" label={({ name, value }) => `${name}: ${value}`}>
                  {pieData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Tooltip contentStyle={{ background: '#111827', border: '1px solid #1e293b', borderRadius: 8, fontSize: 12 }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>

      {/* Recent queries */}
      {data.recent_queries?.length > 0 && (
        <div className="glass-card p-5">
          <h3 className="text-sm font-semibold text-white mb-3">Recent Queries</h3>
          <div className="space-y-2 max-h-64 overflow-y-auto">
            {data.recent_queries.slice(0, 10).map((q, i) => (
              <div key={i} className="flex items-center gap-3 p-2 rounded-lg bg-vox-bg/40 text-xs">
                <span className={`w-1.5 h-1.5 rounded-full flex-shrink-0 ${q.success ? 'bg-emerald-400' : 'bg-red-400'}`} />
                <span className="text-gray-300 flex-1 truncate">{q.query}</span>
                <span className="text-gray-500 font-mono">{q.latency?.total_ms?.toFixed(0) || '—'}ms</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function StatCard({ icon, label, value, color }) {
  return (
    <div className="glass-card p-4 text-center">
      <div className={`${color} mb-1 flex justify-center`}>{icon}</div>
      <p className="text-xl font-bold text-white">{value}</p>
      <p className="text-[10px] text-gray-500">{label}</p>
    </div>
  );
}
