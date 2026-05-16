import { Brain, Circle } from 'lucide-react'

export default function Sidebar({ settings, setSettings, status }) {
  const set = (key, val) => setSettings(prev => ({ ...prev, [key]: val }))

  return (
    <aside className="w-64 flex-shrink-0 bg-surface border-r border-border flex flex-col">
      <div className="p-5 border-b border-border">
        <div className="flex items-center gap-2 text-white/60 text-xs font-mono uppercase tracking-widest">
          <Brain size={12} />
          Settings
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-5 space-y-8">
        {/* Sliders */}
        {[
          { key: 'graph_hops', label: 'Graph Hops', min: 1, max: 3, step: 1 },
          { key: 'top_k', label: 'Top-K Vector Results', min: 3, max: 10, step: 1 },
          { key: 'min_confidence', label: 'Min Confidence', min: 0.5, max: 1.0, step: 0.05 },
        ].map(({ key, label, min, max, step }) => (
          <div key={key} className="group">
            <div className="flex justify-between text-[11px] mb-3">
              <span className="text-white/50 group-hover:text-white/70 transition-colors uppercase tracking-wider">{label}</span>
              <span className="font-mono text-accent font-semibold">{settings[key]}</span>
            </div>
            <input
              type="range" min={min} max={max} step={step}
              value={settings[key]}
              onChange={e => set(key, parseFloat(e.target.value))}
              className="w-full accent-accent"
            />
            <div className="flex justify-between text-[10px] text-white/20 mt-2 font-mono">
              <span>{min}</span><span>{max}</span>
            </div>
          </div>
        ))}
      </div>

      {/* Status */}
      <div className="p-5 border-t border-border space-y-3 bg-bg/50">
        <p className="text-[10px] font-mono text-white/30 uppercase tracking-[0.2em] mb-4">System Nodes</p>
        {status ? (
          <div className="space-y-2.5">
            <StatusPill ok={status.neo4j}  label="Neo4j Aura" />
            <StatusPill ok={status.groq}   label={`Groq · ${status.model.split('-').slice(0,3).join('-')}`} />
            <StatusPill ok={true}           label={`BGE-small · local`} />
            <div className="pt-3 mt-3 border-t border-border/50 text-[10px] font-mono text-white/25 flex justify-between">
              <span>{status.node_count.toLocaleString()} NODES</span>
              <span>{status.relationship_count.toLocaleString()} EDGES</span>
            </div>
          </div>
        ) : (
          <div className="flex items-center gap-2 text-xs text-white/20 font-mono animate-pulse">
            <div className="w-1.5 h-1.5 rounded-full bg-white/20" />
            Connecting to API…
          </div>
        )}
      </div>
    </aside>
  )
}

function StatusPill({ ok, label }) {
  return (
    <div className="flex items-center gap-2.5 text-[11px]">
      <div className={`w-1.5 h-1.5 rounded-full ${ok ? 'bg-green-500 shadow-[0_0_8px_rgba(34,197,94,0.4)]' : 'bg-red-500 shadow-[0_0_8px_rgba(239,68,68,0.4)]'}`} />
      <span className="text-white/60 font-mono truncate">{label}</span>
    </div>
  )
}
