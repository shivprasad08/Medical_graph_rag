import { useState, useEffect } from 'react'
import { fetchStatus } from './api/client'
import Sidebar from './components/Sidebar'
import ChatPanel from './components/ChatPanel'
import GraphPanel from './components/GraphPanel'
import { Activity, MessageSquare, Network } from 'lucide-react'

export default function App() {
  const [tab, setTab] = useState('chat')
  const [status, setStatus] = useState(null)
  const [settings, setSettings] = useState({
    graph_hops: 2,
    top_k: 5,
    min_confidence: 0.75,
  })

  useEffect(() => {
    fetchStatus().then(setStatus).catch(() => setStatus(null))
    // Poll status every 10 seconds
    const interval = setInterval(() => {
      fetchStatus().then(setStatus).catch(() => setStatus(null))
    }, 10000)
    return () => clearInterval(interval)
  }, [])

  return (
    <div className="flex h-screen bg-bg font-sans overflow-hidden">
      {/* Sidebar */}
      <Sidebar settings={settings} setSettings={setSettings} status={status} />

      {/* Main content */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Header */}
        <header className="flex items-center gap-4 px-8 py-5 border-b border-border">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-accent/20 flex items-center justify-center">
              <Activity size={16} className="text-accent" />
            </div>
            <div>
              <h1 className="text-lg font-semibold tracking-tight">Medical Knowledge Graph RAG</h1>
              <p className="text-xs text-white/40 font-mono uppercase tracking-tighter">Neo4j · scispaCy · Groq Llama 3.3</p>
            </div>
          </div>

          {/* Tabs */}
          <div className="ml-auto flex gap-1 bg-surface border border-border rounded-lg p-1">
            {[
              { id: 'chat', label: 'Chat', icon: MessageSquare },
              { id: 'graph', label: 'Graph Explorer', icon: Network },
            ].map(({ id, label, icon: Icon }) => (
              <button
                key={id}
                onClick={() => setTab(id)}
                className={`flex items-center gap-2 px-4 py-1.5 rounded-md text-sm font-medium transition-all ${
                  tab === id
                    ? 'bg-accent text-white shadow-lg shadow-accent/20'
                    : 'text-white/50 hover:text-white/80'
                }`}
              >
                <Icon size={14} />
                {label}
              </button>
            ))}
          </div>
        </header>

        {/* Content */}
        <main className="flex-1 overflow-hidden relative">
          {tab === 'chat'  && <ChatPanel  settings={settings} />}
          {tab === 'graph' && <GraphPanel settings={settings} />}
        </main>
      </div>
    </div>
  )
}
