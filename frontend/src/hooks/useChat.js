import { useState } from 'react'
import { sendChat } from '../api/client'

export function useChat(settings) {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function ask(question) {
    setLoading(true)
    setError(null)
    setMessages(prev => [...prev, { role: 'user', content: question }])
    try {
      const data = await sendChat(question, settings)
      setMessages(prev => [...prev, { role: 'assistant', content: data.answer, meta: data }])
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  function clear() { setMessages([]) }

  return { messages, loading, error, ask, clear }
}
