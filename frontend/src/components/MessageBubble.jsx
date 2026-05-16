import ReactMarkdown from 'react-markdown'
import { ChevronDown, ChevronUp, GitBranch, Search, Clock, Cpu } from 'lucide-react'
import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

export default function MessageBubble({ message }) {
  const [open, setOpen] = useState(false)
  const isUser = message.role === 'user'

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} w-full`}>
      <div className={`max-w-[85%] sm:max-w-[75%] ${isUser ? 'order-2' : 'order-1'}`}>
        {/* Bubble */}
        <div className={`rounded-2xl px-5 py-4 text-[14px] leading-relaxed shadow-sm ${
          isUser
            ? 'bg-accent text-white rounded-br-none shadow-accent/10'
            : 'bg-surface border border-border text-white/90 rounded-bl-none'
        }`}>
          {isUser
            ? message.content
            : <ReactMarkdown className="prose prose-invert prose-sm max-w-none prose-p:leading-relaxed prose-code:bg-white/10 prose-code:px-1 prose-code:rounded">
                {message.content}
              </ReactMarkdown>
          }
        </div>

        {/* Meta — only for assistant messages with graph data */}
        {!isUser && message.meta && (
          <div className="mt-3">
            <button
              onClick={() => setOpen(o => !o)}
              className="flex items-center gap-3 px-2 py-1 rounded-md hover:bg-white/5 transition-all text-[10px] text-white/30 hover:text-white/50 font-mono uppercase tracking-wider"
            >
              <div className="flex items-center gap-1.5">
                <GitBranch size={11} className="text-accent" />
                {message.meta.graph_triples.length} TRIPLES
              </div>
              <div className="w-1 h-1 rounded-full bg-white/10" />
              <div className="flex items-center gap-1.5">
                <Clock size={11} />
                {message.meta.processing_time_ms}MS
              </div>
              {open ? <ChevronUp size={12} className="ml-1" /> : <ChevronDown size={12} className="ml-1" />}
            </button>

            <AnimatePresence>
              {open && (
                <motion.div 
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: 'auto', opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  className="overflow-hidden"
                >
                  <div className="mt-2 rounded-xl border border-border bg-surface/40 p-4 space-y-4 text-[11px] font-mono backdrop-blur-sm">
                    {/* Graph triples */}
                    <div>
                      <div className="flex items-center gap-2 text-white/25 mb-3 uppercase tracking-widest text-[9px]">
                        <GitBranch size={10} className="text-accent" /> Knowledge Retrieval
                      </div>
                      <div className="space-y-1.5">
                        {message.meta.graph_triples.length > 0 ? (
                          message.meta.graph_triples.slice(0, 10).map((t, i) => (
                            <div key={i} className="flex items-center gap-2 group">
                              <span className="text-blue-400 bg-blue-400/5 px-1.5 py-0.5 rounded border border-blue-400/10">{t.source}</span>
                              <span className="text-white/10 text-[9px]">—[{t.relationship}]→</span>
                              <span className={`${nodeColor(t.target_type)} bg-current/5 px-1.5 py-0.5 rounded border border-current/10`}>{t.target}</span>
                              <span className="text-white/10 ml-auto">{Math.min(100, (t.confidence * 100)).toFixed(0)}%</span>
                            </div>
                          ))
                        ) : (
                          <div className="text-white/20 italic">No graph relationships identified for this query.</div>
                        )}
                      </div>
                    </div>

                    {/* Vector matches */}
                    <div className="pt-3 border-t border-border/50">
                      <div className="flex items-center gap-2 text-white/25 mb-3 uppercase tracking-widest text-[9px]">
                        <Search size={10} className="text-green-500" /> Entity Context
                      </div>
                      <div className="flex flex-wrap gap-2">
                        {message.meta.vector_matches.map((m, i) => (
                          <div key={i} className={`flex items-center gap-2 px-2 py-1 rounded border border-white/5 bg-white/5 ${nodeColor(m.type)}/10`}>
                            <span className={nodeColor(m.type)}>{m.name}</span>
                            <span className="text-white/20 text-[9px]">{(m.score * 100).toFixed(0)}%</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        )}
      </div>
    </div>
  )
}

function nodeColor(type) {
  return { 
    Drug: 'text-blue-400', 
    Disease: 'text-red-400', 
    Gene: 'text-green-400', 
    Symptom: 'text-amber-400' 
  }[type] || 'text-white/40'
}
