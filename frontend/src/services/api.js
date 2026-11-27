import axios from 'axios'

// Create Axios client with relative /api proxy support or configured base URL
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  headers: {
    'Content-Type': 'application/json'
  },
  withCredentials: true // Ensures Flask session cookies are sent/received
})

// Automatically attach Bearer token from localStorage to every outgoing request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('trekmate_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
}, (error) => {
  return Promise.reject(error)
})

// Response interceptor to handle 401s and provide clean error messages
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.code === 'ERR_NETWORK') {
      console.error('Backend connection failed. Is the Flask server running?')
    }
    return Promise.reject(error)
  }
)

export default api
