import axios from 'axios'
import type { GenerationResult } from '@/stores/generationStore'

// Create axios instance
const apiClient = axios.create({
  baseURL: '/api',
  timeout: 30000, // 30 seconds for image generation
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add request interceptor for loading states
apiClient.interceptors.request.use(
  (config) => {
    // You can add auth tokens here if needed
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Add response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      // Server responded with error status
      const message = error.response.data?.detail || error.response.statusText
      return Promise.reject(new Error(message))
    } else if (error.request) {
      // Request made but no response
      return Promise.reject(new Error('Network error. Please check your connection.'))
    } else {
      // Something happened in setting up the request
      return Promise.reject(new Error('Request configuration error'))
    }
  }
)

export interface GenerationRequest {
  text: string
  style?: string
  image_style?: string
  async_mode?: boolean
}

export interface HistoryItem {
  id: string
  original_text: string
  copywriting: string
  image_prompt: string
  image_url?: string
  created_at: string
}

export const api = {
  // Generate content
  async generateContent(
    text: string,
    style: string = 'abstract',
    imageStyle: string = 'artistic'
  ): Promise<GenerationResult> {
    const response = await apiClient.post('/generate', {
      text,
      style,
      image_style: imageStyle,
      async_mode: false, // Use sync mode for simplicity
    })
    return response.data
  },

  // Get generation status (for async requests)
  async getGenerationStatus(requestId: string): Promise<GenerationResult> {
    const response = await apiClient.get(`/generate/status/${requestId}`)
    return response.data
  },

  // Get generation history
  async getHistory(limit: number = 20, offset: number = 0): Promise<HistoryItem[]> {
    try {
      const response = await apiClient.get('/history', {
        params: { limit, offset },
      })
      return response.data.results || []
    } catch (error) {
      console.warn('Failed to fetch history from API', error)
      return []
    }
  },

  // Get specific generation result
  async getGenerationResult(resultId: string): Promise<HistoryItem> {
    const response = await apiClient.get(`/history/${resultId}`)
    return response.data
  },

  // Delete generation result
  async deleteGenerationResult(resultId: string): Promise<void> {
    await apiClient.delete(`/history/${resultId}`)
  },

  // Get image info
  async getImageInfo(imageId: string): Promise<any> {
    const response = await apiClient.get(`/images/${imageId}`)
    return response.data
  },

  // List images
  async listImages(limit: number = 20, offset: number = 0): Promise<any[]> {
    const response = await apiClient.get('/images', {
      params: { limit, offset },
    })
    return response.data.images || []
  },

  // Health check
  async healthCheck(): Promise<{ status: string; service: string }> {
    const response = await apiClient.get('/health')
    return response.data
  },
}

// Export the axios instance for advanced usage
export { apiClient }

// Default export
export default api