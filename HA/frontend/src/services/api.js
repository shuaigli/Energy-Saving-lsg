import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
})

// ==================== 仪表盘 ====================
export async function fetchDashboard() {
  const { data } = await api.get('/dashboard')
  return data
}

// ==================== 预测 ====================
export async function fetchPrediction(deviceIds = null) {
  const params = deviceIds ? { device_ids: deviceIds.join(',') } : {}
  const { data } = await api.get('/prediction', { params })
  return data
}

// ==================== 优化/策略 ====================
export async function fetchStrategies() {
  const { data } = await api.get('/strategies')
  return data
}

export async function applyStrategy(strategy) {
  const { data } = await api.post('/optimize', { strategy })
  return data
}

export async function compareStrategies() {
  const { data } = await api.get('/optimize/compare')
  return data
}

// ==================== 设备 ====================
export async function fetchDevices() {
  const { data } = await api.get('/devices')
  return data
}

export async function controlDevice(deviceId, action, params = {}) {
  const { data } = await api.post('/devices/control', {
    device_id: deviceId,
    action,
    params,
  })
  return data
}

// ==================== 异常 ====================
export async function fetchAnomalies(hours = 24) {
  const { data } = await api.get('/anomalies', { params: { hours } })
  return data
}

// ==================== 报告 ====================
export async function fetchReport(type = 'daily') {
  const { data } = await api.post('/reports', { report_type: type })
  return data
}

// ==================== 系统 ====================
export async function fetchSystemStatus() {
  const { data } = await api.get('/status')
  return data
}

export default api
