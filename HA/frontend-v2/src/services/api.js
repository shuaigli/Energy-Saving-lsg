import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' },
})

export const fetchDashboard = () => api.get('/dashboard').then(r => r.data)
export const fetchPrediction = (deviceIds) => api.post('/prediction', { device_ids: deviceIds }).then(r => r.data)
export const fetchStrategies = () => api.get('/strategies').then(r => r.data)
export const applyStrategy = (name) => api.post('/optimize', { strategy: name }).then(r => r.data)
export const fetchDevices = () => api.get('/devices').then(r => r.data)
export const controlDevice = (deviceId, action, params) => api.post('/devices/control', { device_id: deviceId, action, params }).then(r => r.data)
export const fetchAnomalies = () => api.get('/anomalies').then(r => r.data)
export const fetchReport = (type) => api.post('/reports', { type }).then(r => r.data)

export default api
