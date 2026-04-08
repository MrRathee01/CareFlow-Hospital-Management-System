import axios from 'axios'
import { getToken, logout } from './store.js'
import router from './router.js'

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json'
  }
})

// Add auth token to every request
api.interceptors.request.use(config => {
  const token = getToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle 401 errors (expired token)
api.interceptors.response.use(
  response => response,
  error => {
    if (error.response && error.response.status === 401) {
      logout()
      router.push('/login')
    }
    return Promise.reject(error)
  }
)

export default api
