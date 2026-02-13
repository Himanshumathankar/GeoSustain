import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Token is set in authStore after login
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config

    // Handle 401 - try to refresh token
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      
      try {
        const refreshToken = localStorage.getItem('geosustain-auth')
        if (refreshToken) {
          const parsed = JSON.parse(refreshToken)
          if (parsed.state?.refreshToken) {
            const response = await axios.post('/api/v1/auth/refresh', {
              refresh_token: parsed.state.refreshToken
            })
            
            const { access_token } = response.data
            
            // Update stored token
            parsed.state.token = access_token
            localStorage.setItem('geosustain-auth', JSON.stringify(parsed))
            
            // Retry original request
            originalRequest.headers['Authorization'] = `Bearer ${access_token}`
            api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`
            return api(originalRequest)
          }
        }
      } catch {
        // Refresh failed - redirect to login
        localStorage.removeItem('geosustain-auth')
        window.location.href = '/login'
      }
    }
    
    return Promise.reject(error)
  }
)

export default api

// API functions for different services

// AOI Service
export const aoiService = {
  getAll: () => api.get('/api/v1/aoi'),
  getById: (id: number) => api.get(`/api/v1/aoi/${id}`),
  create: (data: object) => api.post('/api/v1/aoi', data),
  update: (id: number, data: object) => api.put(`/api/v1/aoi/${id}`, data),
  delete: (id: number) => api.delete(`/api/v1/aoi/${id}`),
  uploadGeoJSON: (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/api/v1/aoi/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  }
}

// Analysis Service
export const analysisService = {
  // NDVI
  runNDVI: (aoiId: number, startDate: string, endDate: string) =>
    api.post('/api/v1/analysis/ndvi', { aoi_id: aoiId, start_date: startDate, end_date: endDate }),
  getNDVIResults: (aoiId: number) =>
    api.get(`/api/v1/analysis/ndvi/${aoiId}`),
  getNDVITrend: (aoiId: number, months: number = 12) =>
    api.get(`/api/v1/analysis/ndvi/${aoiId}/trend?months=${months}`),
  
  // NDWI
  runNDWI: (aoiId: number, startDate: string, endDate: string) =>
    api.post('/api/v1/analysis/ndwi', { aoi_id: aoiId, start_date: startDate, end_date: endDate }),
  getNDWIResults: (aoiId: number) =>
    api.get(`/api/v1/analysis/ndwi/${aoiId}`),
  
  // Deforestation
  runDeforestation: (aoiId: number, baselineDate: string, analysisDate: string) =>
    api.post('/api/v1/analysis/deforestation', {
      aoi_id: aoiId,
      baseline_date: baselineDate,
      analysis_date: analysisDate
    }),
  getDeforestationResults: (aoiId: number) =>
    api.get(`/api/v1/analysis/deforestation/${aoiId}`),
  
  // LULC
  runLULC: (aoiId: number, analysisDate: string) =>
    api.post('/api/v1/analysis/lulc', { aoi_id: aoiId, analysis_date: analysisDate }),
  getLULCResults: (aoiId: number) =>
    api.get(`/api/v1/analysis/lulc/${aoiId}`)
}

// AI Service
export const aiService = {
  predictDrought: (aoiId: number) =>
    api.post('/api/v1/ai/predict/drought', { aoi_id: aoiId }),
  predictDeforestationRisk: (aoiId: number) =>
    api.post('/api/v1/ai/predict/deforestation-risk', { aoi_id: aoiId }),
  predictCropStress: (aoiId: number) =>
    api.post('/api/v1/ai/predict/crop-stress', { aoi_id: aoiId }),
  getPredictions: (aoiId: number) =>
    api.get(`/api/v1/ai/predictions/${aoiId}`)
}

// Alert Service
export const alertService = {
  getAll: () => api.get('/api/v1/alerts'),
  getById: (id: number) => api.get(`/api/v1/alerts/${id}`),
  create: (data: object) => api.post('/api/v1/alerts', data),
  update: (id: number, data: object) => api.put(`/api/v1/alerts/${id}`, data),
  delete: (id: number) => api.delete(`/api/v1/alerts/${id}`),
  getLogs: (alertId: number) => api.get(`/api/v1/alerts/${alertId}/logs`)
}

// Report Service
export const reportService = {
  getAll: () => api.get('/api/v1/reports'),
  getById: (id: number) => api.get(`/api/v1/reports/${id}`),
  create: (data: object) => api.post('/api/v1/reports', data),
  download: (id: number) => api.get(`/api/v1/reports/${id}/download`, { responseType: 'blob' }),
  delete: (id: number) => api.delete(`/api/v1/reports/${id}`)
}

// Webhook Service
export const webhookService = {
  getAll: () => api.get('/api/v1/webhooks'),
  create: (data: object) => api.post('/api/v1/webhooks', data),
  update: (id: number, data: object) => api.put(`/api/v1/webhooks/${id}`, data),
  delete: (id: number) => api.delete(`/api/v1/webhooks/${id}`),
  test: (id: number) => api.post(`/api/v1/webhooks/${id}/test`)
}
