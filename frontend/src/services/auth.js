import { ref, computed } from 'vue'
import api from './api'

const user = ref(JSON.parse(localStorage.getItem('trekmate_user') || 'null'))
const token = ref(localStorage.getItem('trekmate_token') || null)
const isAuthChecking = ref(false)

const isAuthenticated = computed(() => !!user.value && !!token.value)
const isAdmin = computed(() => user.value?.role === 'admin')
const isStaff = computed(() => user.value?.role === 'staff' || user.value?.role === 'admin')
const isTrekker = computed(() => user.value?.role === 'trekker')

async function initAuth() {
  if (!token.value) {
    user.value = null
    return
  }
  isAuthChecking.value = true
  try {
    const res = await api.get('/auth/me')
    if (res.data?.success && res.data?.user) {
      user.value = res.data.user
      localStorage.setItem('trekmate_user', JSON.stringify(res.data.user))
    }
  } catch (err) {
    // Token expired or invalid
    logoutLocally()
  } finally {
    isAuthChecking.value = false
  }
}

async function login(identifier, password) {
  const res = await api.post('/auth/login', { identifier, password })
  if (res.data?.success) {
    token.value = res.data.token
    user.value = res.data.user
    localStorage.setItem('trekmate_token', res.data.token)
    localStorage.setItem('trekmate_user', JSON.stringify(res.data.user))
    return { success: true, user: res.data.user }
  }
  throw new Error(res.data?.message || 'Login failed')
}

async function register(userData) {
  const res = await api.post('/auth/register', userData)
  if (res.data?.success) {
    token.value = res.data.token
    user.value = res.data.user
    localStorage.setItem('trekmate_token', res.data.token)
    localStorage.setItem('trekmate_user', JSON.stringify(res.data.user))
    return { success: true, user: res.data.user }
  }
  throw new Error(res.data?.message || 'Registration failed')
}

async function logout() {
  try {
    await api.post('/auth/logout')
  } catch (err) {
    // Ignore backend logout error
  } finally {
    logoutLocally()
  }
}

function logoutLocally() {
  token.value = null
  user.value = null
  localStorage.removeItem('trekmate_token')
  localStorage.removeItem('trekmate_user')
}

async function updateProfile(profileData) {
  const res = await api.put('/auth/profile', profileData)
  if (res.data?.success) {
    user.value = res.data.user
    localStorage.setItem('trekmate_user', JSON.stringify(res.data.user))
    return { success: true, user: res.data.user }
  }
  throw new Error(res.data?.message || 'Update failed')
}

export function useAuth() {
  return {
    user,
    token,
    isAuthenticated,
    isAdmin,
    isStaff,
    isTrekker,
    isAuthChecking,
    initAuth,
    login,
    register,
    logout,
    updateProfile
  }
}
