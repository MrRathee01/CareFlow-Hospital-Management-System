import { reactive } from 'vue'
import type { AuthState, Profile, User } from './types'

const state = reactive<AuthState>({
  user: JSON.parse(localStorage.getItem('user') || 'null') as User | null,
  token: localStorage.getItem('token') || null,
  profile: JSON.parse(localStorage.getItem('profile') || 'null') as Profile | null,
})

export function setAuth(user: User, token: string, profile: Profile | null = null): void {
  state.user = user
  state.token = token
  state.profile = profile
  localStorage.setItem('user', JSON.stringify(user))
  localStorage.setItem('token', token)
  if (profile) {
    localStorage.setItem('profile', JSON.stringify(profile))
  }
}

export function logout(): void {
  state.user = null
  state.token = null
  state.profile = null
  localStorage.removeItem('user')
  localStorage.removeItem('token')
  localStorage.removeItem('profile')
}

export function getUser(): User | null {
  return state.user
}

export function getToken(): string | null {
  return state.token
}

export function getProfile(): Profile | null {
  return state.profile
}

export function getState(): AuthState {
  return state
}
