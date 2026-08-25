import { useState, useEffect } from 'react'
import { Video, AlertTriangle, MapPin, Activity } from 'lucide-react'
import { camerasApi, eventsApi, zonesApi } from '../services/api'
import { useWebSocket } from '../services/websocket'
import type { Camera, Event, Zone, EventStats, AlertMessage } from '../types'

export default function Dashboard() {
  const [cameras, setCameras] = useState<Camera[]>([])
  const [events, setEvents] = useState<Event[]>([])
  const [zones, setZones] = useState<Zone[]>([])
  const [stats, setStats] = useState<EventStats | null>(null)

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [camerasRes, eventsRes, zonesRes, statsRes] = await Promise.all([
          camerasApi.getAll(),
          eventsApi.getAll({ limit: 10 }),
          zonesApi.getAll(),
          eventsApi.getStats(),
        ])
        setCameras(camerasRes.data)
        setEvents(eventsRes.data)
        setZones(zonesRes.data)
        setStats(statsRes.data)
      } catch (error) {
        console.error('Error fetching dashboard data:', error)
      }
    }

    fetchData()
  }, [])

  const handleWebSocketMessage = (message: AlertMessage) => {
    if (message.type === 'EVENT' && message.data) {
      setEvents((prev) => [message.data!, ...prev].slice(0, 10))
      // Refresh stats
      eventsApi.getStats().then((res) => setStats(res.data))
    }
  }

  useWebSocket(handleWebSocketMessage)

  const onlineCameras = cameras.filter((c) => c.status === 'online').length

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-white">Dashboard</h1>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-slate-700 rounded-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Cameras Online</p>
              <p className="text-3xl font-bold text-white mt-1">
                {onlineCameras}/{cameras.length}
              </p>
            </div>
            <Video className="w-12 h-12 text-primary-500" />
          </div>
        </div>

        <div className="bg-slate-700 rounded-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Active Zones</p>
              <p className="text-3xl font-bold text-white mt-1">{zones.length}</p>
            </div>
            <MapPin className="w-12 h-12 text-success-500" />
          </div>
        </div>

        <div className="bg-slate-700 rounded-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">New Alerts</p>
              <p className="text-3xl font-bold text-danger-400 mt-1">
                {stats?.new || 0}
              </p>
            </div>
            <AlertTriangle className="w-12 h-12 text-danger-500" />
          </div>
        </div>

        <div className="bg-slate-700 rounded-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Total Events</p>
              <p className="text-3xl font-bold text-white mt-1">
                {stats?.total || 0}
              </p>
            </div>
            <Activity className="w-12 h-12 text-warning-500" />
          </div>
        </div>
      </div>

      {/* Recent Events and Camera Status */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Events */}
        <div className="bg-slate-700 rounded-lg p-6">
          <h2 className="text-lg font-semibold text-white mb-4">Recent Events</h2>
          <div className="space-y-3">
            {events.length === 0 ? (
              <p className="text-slate-400 text-center py-8">No events recorded</p>
            ) : (
              events.map((event) => (
                <div
                  key={event.event_id}
                  className={`p-4 rounded-lg border-l-4 ${
                    event.severity === 'critical'
                      ? 'bg-danger-900/20 border-danger-500'
                      : event.severity === 'high'
                      ? 'bg-warning-900/20 border-warning-500'
                      : 'bg-slate-600 border-slate-500'
                  }`}
                >
                  <div className="flex justify-between items-start">
                    <div>
                      <p className="font-medium text-white">
                        {event.event_type} - {event.object_type}
                      </p>
                      <p className="text-sm text-slate-400">
                        Camera: {event.camera_id} | Zone: {event.zone_id || 'N/A'}
                      </p>
                    </div>
                    <span
                      className={`text-xs px-2 py-1 rounded ${
                        event.status === 'NEW'
                          ? 'bg-danger-500 text-white'
                          : event.status === 'ACKNOWLEDGED'
                          ? 'bg-warning-500 text-black'
                          : 'bg-slate-500 text-white'
                      }`}
                    >
                      {event.status}
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 mt-2">
                    {new Date(event.timestamp).toLocaleString()}
                  </p>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Camera Status */}
        <div className="bg-slate-700 rounded-lg p-6">
          <h2 className="text-lg font-semibold text-white mb-4">Camera Status</h2>
          <div className="space-y-3">
            {cameras.length === 0 ? (
              <p className="text-slate-400 text-center py-8">No cameras configured</p>
            ) : (
              cameras.map((camera) => (
                <div
                  key={camera.id}
                  className="flex items-center justify-between p-4 bg-slate-600 rounded-lg"
                >
                  <div className="flex items-center space-x-3">
                    <div
                      className={`w-3 h-3 rounded-full ${
                        camera.status === 'online'
                          ? 'bg-success-500'
                          : camera.status === 'error'
                          ? 'bg-danger-500'
                          : 'bg-slate-400'
                      }`}
                    />
                    <div>
                      <p className="font-medium text-white">{camera.name}</p>
                      <p className="text-sm text-slate-400">{camera.location || 'No location'}</p>
                    </div>
                  </div>
                  <span
                    className={`text-xs px-2 py-1 rounded ${
                      camera.status === 'online'
                        ? 'bg-success-500/20 text-success-400'
                        : 'bg-slate-500/20 text-slate-400'
                    }`}
                  >
                    {camera.status}
                  </span>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
