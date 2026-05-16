import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export const sendChat = (question, settings) =>
  api.post('/chat', { question, ...settings }).then(r => r.data)

export const fetchGraph = (entity, settings) =>
  api.get(`/graph/${encodeURIComponent(entity)}`, { params: settings }).then(r => r.data)

export const fetchStatus = () =>
  api.get('/status').then(r => r.data)
