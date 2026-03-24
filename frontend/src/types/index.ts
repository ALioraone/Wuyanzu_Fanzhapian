export * from './api'

// Common types
export interface Option {
  value: string
  label: string
  description: string
}

export interface StyleOption extends Option {
  icon?: string
}

// API response types
export interface ApiResponse<T> {
  data: T
  message?: string
  success: boolean
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  limit: number
  hasMore: boolean
}