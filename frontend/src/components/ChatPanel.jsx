import { useRef, useEffect } from 'react'
import { Send, Loader2, Sparkles, MessageSquare } from 'lucide-react'
import { useState } from 'react'
import { useChat } from '../hooks/useChat'
import MessageBubble from './MessageBubble'
import { motion } from 'framer-motion'

const EXAMPLES = [
  "What drugs treat Type 2 Diabetes but interact with ACE inhibitors?",
  "What are the known side effects of Metformin?",
  "Which genes are associated with hypertension?",
  "What are the typical symptoms of hyperglycemia?",
]

export default function ChatPanel({ settings }) {
  const { messages, loading, error, ask, clear } = useChat(settings)
  const [input, setInput] = useState('')
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  function submit(q) {
    const question = q || input.trim()
    if (!question || loading) return
    setInput('')
    ask(question)
  }

  return (
    <div className="flex flex-col h-full bg-bg/20">
      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-4 sm:px-8 py-8 space-y-6 scroll-smooth">
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full gap-8 max-w-2xl mx-auto">
            <div className="text-center space-y-2">
              <div className="w-12 h-12 rounded-2xl bg-accent/10 flex items-center justify-center mx-auto mb-4 border border-accent/20">
                <MessageSquare className="text-accent" size={24} />
              </div>
              <h2 className="text-xl font-semibold text-white/80">Clinical Intelligence Interface</h2>
              <p className="text-sm text-white/30 max-w-xs mx-auto">Ask clinical questions to explore relationships in the medical knowledge graph.</p>
            </div>
            
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 w-full">
              {EXAMPLES.map((ex, i) => (
                <motion.button
                  key={i}
                  whileHover={{ y: -2, borderColor: 'rgba(79, 110, 247, 0.4)' }}
                  onClick={() => submit(ex)}
                  className="text-left p-4 rounded-xl border border-border bg-surface/50 hover:bg-accent/5 transition-all group"
                >
                  <div className="flex justify-between items-start mb-2">
                    <Sparkles size={12} className="text-accent opacity-0 group-hover:opacity-100 transition-opacity" />
                  </div>
                  <p className="text-[12px] text-white/50 group-hover:text-white/80 leading-relaxed">{ex}</p>
                </motion.button>
              ))}
            </div>
          </div>
        ) : (
          <div className="max-w-4xl mx-auto w-full space-y-6">
            {messages.map((m, i) => <MessageBubble key={i} message={m} />)}
          </div>
        )}

        {loading && (
          <div className="max-w-4xl mx-auto w-full flex justify-start">
            <div className="bg-surface border border-border rounded-2xl rounded-bl-none px-5 py-4 flex items-center gap-3 shadow-lg">
              <Loader2 size={16} className="text-accent animate-spin" />
              <span className="text-xs font-mono text-white/30 uppercase tracking-widest">Traversing Knowledge Graph…</span>
            </div>
          </div>
        )}

        {error && (
          <div className="max-w-4xl mx-auto w-full text-xs text-red-400 font-mono bg-red-500/10 border border-red-500/20 rounded-xl px-4 py-3 flex items-center gap-3">
            <div className="w-1.5 h-1.5 rounded-full bg-red-500 animate-pulse" />
            API Error: {error}
          </div>
        )}

        <div ref={bottomRef} className="h-4" />
      </div>

      {/* Input */}
      <div className="px-4 sm:px-8 py-6 border-t border-border bg-surface/30 backdrop-blur-md">
        <div className="max-w-4xl mx-auto flex gap-4">
          <div className="flex-1 relative group">
            <input
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && !e.shiftKey && submit()}
              placeholder="Query clinical data (e.g. 'What drugs treat T2DM?')"
              className="w-full bg-surface border border-border rounded-xl px-5 py-4 text-sm text-white placeholder-white/20 focus:outline-none focus:border-accent/60 focus:ring-1 focus:ring-accent/20 transition-all shadow-inner"
            />
            <div className="absolute right-4 top-1/2 -translate-y-1/2 flex items-center gap-2 text-[10px] font-mono text-white/10 group-focus-within:text-white/20 transition-colors pointer-events-none">
              <kbd className="px-1.5 py-0.5 rounded border border-white/5 bg-white/5">ENTER</kbd>
            </div>
          </div>
          <button
            onClick={() => submit()}
            disabled={loading || !input.trim()}
            className={`flex items-center justify-center w-14 rounded-xl transition-all shadow-lg shadow-accent/10 ${
              loading || !input.trim() 
                ? 'bg-surface border border-border text-white/20' 
                : 'bg-accent hover:bg-accent/80 text-white active:scale-95 hover:shadow-accent/20'
            }`}
          >
            {loading ? <Loader2 size={18} className="animate-spin" /> : <Send size={18} />}
          </button>
        </div>
        <p className="max-w-4xl mx-auto text-center mt-3 text-[10px] text-white/10 uppercase tracking-[0.2em] font-mono">
          Clinical Decision Support System · For research only
        </p>
      </div>
    </div>
  )
}
