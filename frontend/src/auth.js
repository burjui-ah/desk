import api from './api'

export function getStoredUser() {
  try {
    return JSON.parse(localStorage.getItem('me') || 'null')
  } catch {
    return null
  }
}

export async function refreshUser() {
  const { data } = await api.get('/auth/me')
  localStorage.setItem('me', JSON.stringify(data))
  return data
}

export function clearAuth() {
  localStorage.removeItem('token')
  localStorage.removeItem('me')
}
