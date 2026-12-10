import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const api = axios.create({ baseURL: API_URL, timeout: 15000 })

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('hm_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export function apiErrorMessage(error) {
  if (axios.isCancel(error)) return 'Request cancelled.'
  if (error?.code === 'ECONNABORTED') {
    return "The server is taking too long to respond. It may still be waking up - please try again."
  }
  return error?.response?.data?.detail || error?.message || 'Something went wrong. Please try again.'
}

export default api
