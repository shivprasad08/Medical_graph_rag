import { useState } from 'react'
import { fetchGraph } from '../api/client'

export function useGraph(settings) {
  const [graphData, setGraphData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function search(entity) {
    if (!entity) return
    setLoading(true)
    setError(null)
    try {
      const data = await fetchGraph(entity, settings)
      setGraphData(data)
    } catch (e) {
      setError(e.response?.data?.detail || e.message)
      setGraphData(null)
    } finally {
      setLoading(false)
    }
  }

  return { graphData, loading, error, search }
}
