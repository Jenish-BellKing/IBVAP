import axios from 'axios'
import type { Camera, Zone, Event, EventStats } from '../types'

const api = axios.create({
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Cameras API
export const camerasApi = {
  getAll: () => api.get<Camera[]>('/cameras'),
  get: (id: string) => api.get<Camera>(`/cameras/${id}`),
  create: (data: Partial<Camera>) => api.post<Camera>('/cameras', data),
  update: (id: string, data: Partial<Camera>) => api.put<Camera>(`/cameras/${id}`, data),
  delete: (id: string) => api.delete(`/cameras/${id}`),
  getStatus: (id: string) => api.get(`/cameras/${id}/status`),
}

// Zones API
export const zonesApi = {
  getAll: (cameraId?: string) =>
    api.get<Zone[]>('/zones', { params: { camera_id: cameraId } }),
  get: (id: string) => api.get<Zone>(`/zones/${id}`),
  create: (data: Partial<Zone>) => api.post<Zone>('/zones', data),
  update: (id: string, data: Partial<Zone>) => api.put<Zone>(`/zones/${id}`, data),
  delete: (id: string) => api.delete(`/zones/${id}`),
}

// Events API
export const eventsApi = {
  getAll: (params?: {
    camera_id?: string
    zone_id?: string
    event_type?: string
    status?: string
    severity?: string
    limit?: number
    offset?: number
  }) => api.get<Event[]>('/events', { params }),
  get: (id: string) => api.get<Event>(`/events/${id}`),
  getStats: () => api.get<EventStats>('/events/stats'),
  acknowledge: (id: string, data?: { acknowledged_by?: string; notes?: string }) =>
    api.post<Event>(`/events/${id}/acknowledge`, data),
  resolve: (id: string, data?: { resolved_by?: string; notes?: string }) =>
    api.post<Event>(`/events/${id}/resolve`, data),
  markFalsePositive: (id: string, data?: { resolved_by?: string; notes?: string }) =>
    api.post<Event>(`/events/${id}/false-positive`, data),
}

// Health API
export const healthApi = {
  check: () => api.get('/health'),
  checkDb: () => api.get('/health/db'),
  checkDetailed: () => api.get('/health/detailed'),
}

export default api
