import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import endpoints from '../services/endpoints'

function getStoredUser() {
  try {
    const raw = localStorage.getItem('user')
    return raw && raw !== 'undefined' ? JSON.parse(raw) : null
  } catch {
    return null
  }
}

export const useAuthStore = defineStore('auth', () => {
  // --- State ---
  const user = ref(getStoredUser())
  const token = ref(localStorage.getItem('token') || null)
  const loading = ref(false)
  const error = ref(null)

  // --- Getters ---
  const isAuthenticated = computed(() => !!token.value)

  // --- Helper to normalize backend auth payload ---
  function setAuthSession(data) {
    token.value = data.token
    user.value = {
      id: data.user_id,
      username: data.username,
      email: data.email,
      is_demo: data.is_demo
    }
    localStorage.setItem('token', token.value)
    localStorage.setItem('user', JSON.stringify(user.value))
  }

  // --- Actions ---
  async function register(userData) {
    loading.value = true
    error.value = null
    try {
      const response = await endpoints.register(userData)
      setAuthSession(response.data)
    } catch (err) {
      const data = err.response?.data
      if (data && typeof data === 'object') {
        // Grab the first DRF field validation message (e.g., username or password error)
        const firstKey = Object.keys(data)[0]
        const firstMsg = Array.isArray(data[firstKey]) ? data[firstKey][0] : data[firstKey]
        error.value = firstMsg || 'Registration failed.'
      } else {
        error.value = 'Registration failed.'
      }
      throw err
    } finally {
      loading.value = false
    }
  }

  async function login(credentials) {
    loading.value = true
    error.value = null
    try {
      const response = await endpoints.login(credentials)
      setAuthSession(response.data)
    } catch (err) {
      error.value =
        err.response?.data?.non_field_errors?.[0] ||
        err.response?.data?.detail ||
        'Login failed'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function logout() {
    try {
      if (token.value) {
        await endpoints.logout()
      }
    } catch {
      // Ignore network/401 errors on logout so local session always clears
    } finally {
      user.value = null
      token.value = null
      localStorage.removeItem('user')
      localStorage.removeItem('token')
    }
  }

  async function loginDemo() {
    loading.value = true
    error.value = null
    try {
      const response = await endpoints.demo({})
      setAuthSession(response.data)
    } catch (err) {
      error.value = err.response?.data?.detail || 'Demo login failed.'
      throw err
    } finally {
      loading.value = false
    }
  }

  return {
    user,
    token,
    loading,
    error,
    isAuthenticated,
    register,
    login,
    logout,
    loginDemo
  }
})
