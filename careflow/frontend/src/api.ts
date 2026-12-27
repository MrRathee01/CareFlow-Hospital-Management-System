import axios, { type AxiosInstance, type InternalAxiosRequestConfig } from 'axios'
import { getToken, logout } from './store'
import router from './router'

const api: AxiosInstance = axios.create({
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = getToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      logout()
      router.push('/login')
    }
    return Promise.reject(error)
  }
)

export default api
