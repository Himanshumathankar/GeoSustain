import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import api from '@/services/api'

// Demo mode flag - set to true to bypass API calls
const DEMO_MODE = true

// Demo user for testing
const DEMO_USER: User = {
  id: 1,
  email: 'demo@geosustain.com',
  full_name: 'Demo User',
  organization: 'GeoSustain Demo',
  role: 'admin',
  is_active: true,
  created_at: new Date().toISOString()
}

export interface User {
  id: number
  email: string
  full_name: string
  organization?: string
  role: string
  is_active: boolean
  created_at: string
}

interface AuthState {
  user: User | null
  token: string | null
  refreshToken: string | null
  isAuthenticated: boolean
  isLoading: boolean
  
  // Actions
  login: (email: string, password: string) => Promise<void>
  signup: (data: SignupData) => Promise<void>
  logout: () => void
  checkAuth: () => Promise<void>
  updateUser: (user: User) => void
  setLoading: (loading: boolean) => void
}

interface SignupData {
  email: string
  password: string
  full_name: string
  organization?: string
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      token: null,
      refreshToken: null,
      isAuthenticated: false,
      isLoading: true,

      login: async (email: string, password: string) => {
        set({ isLoading: true })
        
        // Demo mode - bypass API
        if (DEMO_MODE) {
          await new Promise(resolve => setTimeout(resolve, 500)) // Simulate API delay
          
          // Accept any credentials or demo credentials
          if (email === 'demo@geosustain.com' || email) {
            set({
              token: 'demo-token-123',
              refreshToken: 'demo-refresh-token-456',
              user: { ...DEMO_USER, email, full_name: email.split('@')[0] },
              isAuthenticated: true,
              isLoading: false
            })
            return
          }
          set({ isLoading: false })
          throw new Error('Invalid credentials')
        }
        
        try {
          const formData = new FormData()
          formData.append('username', email)
          formData.append('password', password)
          
          const response = await api.post('/api/v1/auth/login', formData, {
            headers: { 'Content-Type': 'multipart/form-data' }
          })
          
          const { access_token, refresh_token, user } = response.data
          
          set({
            token: access_token,
            refreshToken: refresh_token,
            user,
            isAuthenticated: true,
            isLoading: false
          })
          
          // Set token in API instance
          api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`
        } catch (error) {
          set({ isLoading: false })
          throw error
        }
      },

      signup: async (data: SignupData) => {
        set({ isLoading: true })
        
        // Demo mode - bypass API
        if (DEMO_MODE) {
          await new Promise(resolve => setTimeout(resolve, 500))
          set({
            token: 'demo-token-123',
            refreshToken: 'demo-refresh-token-456',
            user: { ...DEMO_USER, email: data.email, full_name: data.full_name, organization: data.organization },
            isAuthenticated: true,
            isLoading: false
          })
          return
        }
        
        try {
          const response = await api.post('/api/v1/auth/register', data)
          
          const { access_token, refresh_token, user } = response.data
          
          set({
            token: access_token,
            refreshToken: refresh_token,
            user,
            isAuthenticated: true,
            isLoading: false
          })
          
          api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`
        } catch (error) {
          set({ isLoading: false })
          throw error
        }
      },

      logout: () => {
        set({
          user: null,
          token: null,
          refreshToken: null,
          isAuthenticated: false,
          isLoading: false
        })
        delete api.defaults.headers.common['Authorization']
      },

      checkAuth: async () => {
        const { token, user } = get()
        
        if (!token) {
          set({ isLoading: false, isAuthenticated: false })
          return
        }

        // Demo mode - if we have a token and user, consider authenticated
        if (DEMO_MODE) {
          if (token && user) {
            set({ isLoading: false, isAuthenticated: true })
          } else {
            set({ isLoading: false, isAuthenticated: false })
          }
          return
        }

        try {
          api.defaults.headers.common['Authorization'] = `Bearer ${token}`
          const response = await api.get('/api/v1/auth/me')
          
          set({
            user: response.data,
            isAuthenticated: true,
            isLoading: false
          })
        } catch {
          // Token invalid/expired
          set({
            user: null,
            token: null,
            refreshToken: null,
            isAuthenticated: false,
            isLoading: false
          })
          delete api.defaults.headers.common['Authorization']
        }
      },

      updateUser: (user: User) => set({ user }),
      
      setLoading: (isLoading: boolean) => set({ isLoading })
    }),
    {
      name: 'geosustain-auth',
      partialize: (state) => ({
        token: state.token,
        refreshToken: state.refreshToken,
        user: state.user
      })
    }
  )
)
