import { useState } from 'react'
import { Search, Loader2, Info, Network } from 'lucide-react'
import { useGraph } from '../hooks/useGraph'
import GraphCanvas from './GraphCanvas'
import NodeLegend from './NodeLegend'
import { motion, AnimatePresence } from 'framer-motion'

const EXAMPLES = ['Diabetes', 'Metformin', 'BRCA1', 'Hypertension', 'Aspirin']

export default function GraphPanel({ settings }) {
  const [query, setQuery] = useState('')
  const { graphData, loading, error, search } = useGraph(settings)

  const nodeCounts = graphData
    ? graphData.nodes.reduce((acc, n) => ({ ...acc, [n.type]: (acc[n.type] || 0) + 1 }), {})
    : {}

  return (
    <div className="flex flex-col h-full px-4 sm:px-8 py-8 gap-6">
      {/* Search area */}
      <div className="max-w-4xl mx-auto w-full space-y-4">
        <div className="flex gap-3">
          <div className="relative flex-1 group">
            <Search size={16} className="absolute left-4 top-1/2 -translate-y-1/2 text-white/20 group-focus-within:text-accent transition-colors" />
            <input
              value={query}
              onChange={e => setQuery(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && search(query)}
              placeholder="Search entity neighborhood (e.g. 'Metformin', 'Type 2 Diabetes')"
              className="w-full bg-surface border border-border rounded-xl pl-11 pr-4 py-4 text-sm text-white placeholder-white/20 focus:outline-none focus:border-accent/60 transition-all shadow-inner"
            />
          </div>
          <button
            onClick={() => search(query)}
            disabled={loading || !query.trim()}
            className="bg-accent hover:bg-accent/80 disabled:bg-surface disabled:border disabled:border-border rounded-xl px-8 text-sm font-semibold transition-all shadow-lg shadow-accent/10 flex items-center gap-2"
          >
            {loading ? <Loader2 size={16} className="animate-spin" /> : <Network size={16} />}
            {loading ? 'Analyzing…' : 'Explore'}
          </button>
        </div>

        {/* Example chips */}
        <div className="flex gap-2 flex-wrap items-center">
          <span className="text-[10px] text-white/20 uppercase tracking-widest font-mono">Popular:</span>
          {EXAMPLES.map(ex => (
            <button
              key={ex}
              onClick={() => { setQuery(ex); search(ex) }}
              className="text-[11px] px-3 py-1 rounded-full border border-border text-white/40 hover:text-white/80 hover:border-accent/40 hover:bg-accent/5 transition-all"
            >
              {ex}
            </button>
          ))}
        </div>
      </div>

      {/* Main Graph Area */}
      <div className="flex-1 min-h-0 flex flex-col gap-4">
        <AnimatePresence mode="wait">
          {error && (
            <motion.div 
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="text-xs text-red-400 font-mono bg-red-500/10 border border-red-500/20 rounded-xl px-4 py-3 flex items-center gap-3"
            >
              <div className="w-1.5 h-1.5 rounded-full bg-red-500 animate-pulse" />
              {error}
            </motion.div>
          )}

          {graphData ? (
            <motion.div 
              key="graph-content"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="flex-1 flex flex-col gap-4 min-h-0"
            >
              {/* Stats & Legend */}
              <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 px-2">
                <NodeLegend counts={nodeCounts} />
                <div className="flex items-center gap-3 text-[10px] font-mono text-white/20 uppercase tracking-widest bg-white/5 px-3 py-1.5 rounded-lg border border-white/5">
                  <span className="flex items-center gap-1.5"><Info size={11} className="text-accent" /> {graphData.nodes.length} NODES</span>
                  <div className="w-1 h-1 rounded-full bg-white/10" />
                  <span>{graphData.edges.length} EDGES</span>
                </div>
              </div>

              {/* Canvas Container */}
              <div className="flex-1 rounded-3xl border border-border bg-surface/50 overflow-hidden relative group shadow-2xl">
                <div className="absolute inset-0 bg-[radial-gradient(circle_at_center,rgba(79,110,247,0.03)_0%,transparent_70%)] pointer-events-none" />
                <GraphCanvas nodes={graphData.nodes} edges={graphData.edges} />
                
                {/* Canvas overlays */}
                <div className="absolute top-4 right-4 flex flex-col gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                    <div className="bg-bg/80 backdrop-blur-md border border-border rounded-lg p-2 text-[9px] font-mono text-white/30 uppercase tracking-tighter">
                        Drag to move · Scroll to zoom
                    </div>
                </div>
              </div>

              {/* Edge table */}
              <div className="h-48 overflow-hidden flex flex-col rounded-2xl border border-border bg-surface/30 backdrop-blur-sm">
                <div className="px-4 py-2.5 border-b border-border/50 bg-white/5 flex justify-between items-center">
                    <span className="text-[10px] font-mono text-white/40 uppercase tracking-widest flex items-center gap-2">
                        <Network size={12} className="text-accent" /> Relationship Registry
                    </span>
                </div>
                <div className="flex-1 overflow-y-auto">
                  <table className="w-full text-left">
                    <thead className="sticky top-0 bg-surface/90 backdrop-blur-md text-[10px] font-mono text-white/20 uppercase tracking-widest">
                      <tr>
                        <th className="px-4 py-2 font-medium">Source Entity</th>
                        <th className="px-4 py-2 font-medium">Mechanism</th>
                        <th className="px-4 py-2 font-medium">Target Entity</th>
                        <th className="px-4 py-2 font-medium">Confidence</th>
                      </tr>
                    </thead>
                    <tbody className="text-[11px] font-mono">
                      {graphData.edges.map((e, i) => {
                        const src = graphData.nodes.find(n => n.id === e.source)
                        const tgt = graphData.nodes.find(n => n.id === e.target)
                        return (
                          <tr key={i} className="border-b border-white/5 hover:bg-white/5 transition-colors">
                            <td className="px-4 py-2 text-blue-400/80">{src?.label}</td>
                            <td className="px-4 py-2 text-white/20 italic">{e.relationship}</td>
                            <td className={`px-4 py-2 ${nodeColor(tgt?.type)}/80`}>{tgt?.label}</td>
                            <td className="px-4 py-2">
                                <div className="flex items-center gap-2">
                                    <div className="flex-1 h-1 bg-white/5 rounded-full overflow-hidden max-w-[40px]">
                                        <div className="h-full bg-accent/40" style={{ width: `${Math.min(100, (e.confidence * 100))}%` }} />
                                    </div>
                                    <span className="text-white/30">{Math.min(100, (e.confidence * 100)).toFixed(0)}%</span>
                                </div>
                            </td>
                          </tr>
                        )
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
            </motion.div>
          ) : !loading && (
            <motion.div 
              key="empty-state"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="flex-1 flex flex-col items-center justify-center gap-4 text-center"
            >
              <div className="w-16 h-16 rounded-full bg-surface border border-border flex items-center justify-center text-white/10 mb-2 shadow-inner">
                <Network size={32} />
              </div>
              <div className="space-y-1">
                <h3 className="text-white/60 font-medium">Knowledge Graph Explorer</h3>
                <p className="text-xs text-white/20 max-w-xs mx-auto leading-relaxed">Search for a disease, drug, or gene to visualize its clinical ecosystem.</p>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  )
}

const nodeColor = t => ({ 
    Drug: 'text-blue-400', 
    Disease: 'text-red-400', 
    Gene: 'text-green-400', 
    Symptom: 'text-amber-400' 
}[t] || 'text-white/40')
