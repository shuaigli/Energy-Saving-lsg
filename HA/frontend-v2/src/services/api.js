import axios from 'axios'

const TOKEN_KEY = 'smartshop_token'
const USER_KEY = 'smartshop_user'

export const getToken = () => localStorage.getItem(TOKEN_KEY)
export const setAuth = (token, username) => {
  localStorage.setItem(TOKEN_KEY, token)
  localStorage.setItem(USER_KEY, username)
}
export const clearAuth = () => {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(USER_KEY)
  localStorage.removeItem('smartshop_auth')
}

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' },
})

// 请求拦截器：自动附带 Bearer token
api.interceptors.request.use((config) => {
  const token = getToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 响应拦截器：401 时清除会话并跳转登录页
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      clearAuth()
      if (window.location.pathname !== '/') {
        window.location.href = '/'
      }
    }
    return Promise.reject(error)
  }
)

// 认证
export const login = (username, password) => api.post('/auth/login', { username, password }).then(r => r.data)
export const logout = () => api.post('/auth/logout').catch(() => {})

export const fetchDashboard = () => api.get('/dashboard').then(r => r.data)
export const fetchPrediction = (deviceIds) => api.post('/prediction', { device_ids: deviceIds }).then(r => r.data)
export const fetchStrategies = () => api.get('/strategies').then(r => r.data)
export const applyStrategy = (name) => api.post('/optimize', { strategy: name }).then(r => r.data)
export const fetchDevices = () => api.get('/devices').then(r => r.data)
export const controlDevice = (deviceId, action, params) => api.post('/devices/control', { device_id: deviceId, action, params }).then(r => r.data)
export const fetchAnomalies = () => api.get('/anomalies').then(r => r.data)
export const fetchReport = (type) => api.post('/reports', { type }).then(r => r.data)

export default api
