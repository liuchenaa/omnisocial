import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || '')

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.role === 'admin')

  async function login(username, password, role) {
    const res = await api.post('/users/login', { username, password, role })
    token.value = res.data.access_token
    user.value = { username, nickname: res.data.nickname, role: res.data.role }
    localStorage.setItem('token', token.value)
    localStorage.setItem('role', res.data.role)
    return res.data
  }

  async function register(username, password, nickname) {
    const res = await api.post('/users/register', { username, password, nickname })
    token.value = res.data.access_token
    user.value = { username, nickname: res.data.nickname, role: res.data.role }
    localStorage.setItem('token', token.value)
    localStorage.setItem('role', res.data.role)
    return res.data
  }

  async function fetchMe() {
    const res = await api.get('/users/me')
    user.value = res.data
    localStorage.setItem('role', res.data.role)
    return res.data
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('role')
  }

  return { user, token, isLoggedIn, isAdmin, login, register, fetchMe, logout }
})
