export type UserRole = 'admin' | 'doctor' | 'patient'

export interface User {
  id: number
  username: string
  email: string
  role: UserRole
  is_active: boolean
  created_at?: string | null
}

export interface Profile {
  id: number
  user_id: number
  name: string
  [key: string]: unknown
}

export interface AuthState {
  user: User | null
  token: string | null
  profile: Profile | null
}

export interface PaginationMeta {
  page: number
  per_page: number
  total: number
  pages: number
  has_next: boolean
  has_prev: boolean
}

export interface PaginatedResponse<T> {
  items: T[]
  pagination: PaginationMeta
}
