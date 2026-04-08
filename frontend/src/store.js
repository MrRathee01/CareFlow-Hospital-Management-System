import { reactive } from 'vue'

const state = reactive({
  user: JSON.parse(localStorage.getItem('user') || 'null'),
  token: localStorage.getItem('token') || null,
  profile: JSON.parse(localStorage.getItem('profile') || 'null')
})

export function setAuth(user, token, profile = null) {
  state.user = user
  state.token = token
  state.profile = profile
  localStorage.setItem('user', JSON.stringify(user))
  localStorage.setItem('token', token)
  if (profile) {
    localStorage.setItem('profile', JSON.stringify(profile))
  }
}

export function logout() {
  state.user = null
  state.token = null
  state.profile = null
  localStorage.removeItem('user')
  localStorage.removeItem('token')
  localStorage.removeItem('profile')
}

export function getUser() {
  return state.user
}

export function getToken() {
  return state.token
}

export function getProfile() {
  return state.profile
}

export function getState() {
  return state
}
