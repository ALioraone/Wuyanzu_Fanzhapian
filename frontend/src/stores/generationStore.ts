import { create } from 'zustand'
import { api } from '@/services/api'

export interface GenerationResult {
  request_id: string
  original_text: string
  copywriting: string
  image_prompt: string
  image_url?: string
  status: string
  message?: string
}

interface GenerationStore {
  // State
  currentResult: GenerationResult | null
  history: GenerationResult[]
  isLoading: boolean
  error: string | null

  // Actions
  generateContent: (text: string, style: string, imageStyle: string) => Promise<void>
  clearResult: () => void
  addToHistory: (result: GenerationResult) => void
  loadHistory: () => Promise<void>
  clearError: () => void
}

export const useGenerationStore = create<GenerationStore>((set, get) => ({
  // Initial state
  currentResult: null,
  history: [],
  isLoading: false,
  error: null,

  // Generate content
  generateContent: async (text: string, style: string, imageStyle: string) => {
    set({ isLoading: true, error: null })

    try {
      const result = await api.generateContent(text, style, imageStyle)
      set({ currentResult: result, isLoading: false })

      // Add to history
      get().addToHistory(result)
    } catch (error: any) {
      set({
        error: error.message || 'Failed to generate content',
        isLoading: false
      })
    }
  },

  // Clear current result
  clearResult: () => {
    set({ currentResult: null })
  },

  // Add result to history
  addToHistory: (result: GenerationResult) => {
    set((state) => ({
      history: [result, ...state.history.slice(0, 49)] // Keep last 50 items
    }))

    // Save to local storage
    try {
      const history = get().history
      localStorage.setItem('generationHistory', JSON.stringify(history))
    } catch (error) {
      console.warn('Failed to save history to local storage', error)
    }
  },

  // Load history from local storage
  loadHistory: async () => {
    try {
      // Load from local storage
      const savedHistory = localStorage.getItem('generationHistory')
      if (savedHistory) {
        const history = JSON.parse(savedHistory)
        set({ history })
      }

      // Also try to load from API
      try {
        const apiHistory = await api.getHistory()
        // Merge with local history
        set((state) => ({
          history: [...apiHistory, ...state.history].slice(0, 50)
        }))
      } catch (error) {
        console.warn('Failed to load history from API', error)
      }
    } catch (error) {
      console.warn('Failed to load history', error)
    }
  },

  // Clear error
  clearError: () => {
    set({ error: null })
  },
}))

// Load history on store initialization
if (typeof window !== 'undefined') {
  useGenerationStore.getState().loadHistory()
}