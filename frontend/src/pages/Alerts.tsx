import { useState, useEffect } from 'react'
import { Bell, AlertTriangle, CheckCircle, X } from 'lucide-react'
import { eventsApi } from '../services/api'
import { useWebSocket } from '../services/websocket'
import type { Event, AlertMessage } from '../types'

export default function Alerts() {
  const [alerts, setAlerts] = useState<Event[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchAlerts()
  }, [])

  const fetchAlerts = async () => {
    setLoading(true)
    try {
      const response = await eventsApi.getAll({ status: 'NEW', limit: 50 })
      setAlerts(response.data)
    } catch (error) {
      console.error('Error fetching alerts:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleWebSocketMessage = (message: AlertMessage) => {
    if (message.type === 'EVENT' && message.data && message.data.status === 'NEW') {
      setAlerts((prev) => [message.data!, ...prev])
    }
  }

  useWebSocket(handleWebSocketMessage)

  const handleAcknowledge = async (eventId: string) => {
    try {
      await eventsApi.acknowledge(eventId, { acknowledged_by: 'operator' })
      setAlerts((prev) => prev.filter((a) => a.event_id !== eventId))
    } catch (error) {
      console.error('Error acknowledging alert:', error)
    }
  }

  const handleResolve = async (eventId: string) => {
    try {
      await eventsApi.resolve(eventId, { resolved_by: 'operator' })
      setAlerts((prev) => prev.filter((a) => a.event_id !== eventId))
    } catch (error) {
      console.error('Error resolving alert:', error)
    }
  }

  const getSeverityStyles = (severity: string) => {
    switch (severity) {
      case 'critical':
        return {
          bg: 'bg-danger-900/30',
          border: 'border-danger-500',
          text: 'text-danger-400',
          pulse: true,
        }
      case 'high':
        return {
          bg: 'bg-warning-900/30',
          border: 'border-warning-500',
          text: 'text-warning-400',
          pulse: false,
        }
      default:
        return {
          bg: 'bg-slate-700',
          border: 'border-slate-500',
          text: 'text-slate-300',
          pulse: false,
        }
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div className="flex items-center space-x-3">
          <h1 className="text-2xl font-bold text-white">Active Alerts</h1>
          {alerts.length > 0 && (
            <span className="px-3 py-1 bg-danger-500 text-white text-sm font-bold rounded-full animate-pulse">
              {alerts.length}
            </span>
          )}
        </div>
        <button
          onClick={fetchAlerts}
          className="px-4 py-2 bg-slate-700 text-white rounded-lg hover:bg-slate-600 transition-colors"
        >
          Refresh
        </button>
      </div>

      {loading ? (
        <div className="text-center py-12">
          <p className="text-slate-400">Loading alerts...</p>
        </div>
      ) : alerts.length === 0 ? (
        <div className="bg-slate-700 rounded-lg p-12 text-center">
          <Bell className="w-16 h-16 text-success-500 mx-auto mb-4" />
          <p className="text-success-400 text-lg font-medium">No Active Alerts</p>
          <p className="text-slate-500 mt-2">All clear. New intrusion events will appear here.</p>
        </div>
      ) : (
        <div className="space-y-4">
          {alerts.map((alert) => {
            const styles = getSeverityStyles(alert.severity)
            return (
              <div
                key={alert.event_id}
                className={`${styles.bg} border-l-4 ${styles.border} rounded-lg p-6 ${
                  styles.pulse ? 'alert-pulse' : ''
                }`}
              >
                <div className="flex justify-between items-start">
                  <div className="flex items-start space-x-4">
                    <AlertTriangle className={`w-8 h-8 ${styles.text} mt-1`} />
                    <div>
                      <div className="flex items-center space-x-2">
                        <h3 className={`text-lg font-bold ${styles.text}`}>
                          {alert.severity.toUpperCase()} ALERT
                        </h3>
                        <span className="text-slate-400">•</span>
                        <span className="text-white">{alert.event_type}</span>
                      </div>
                      <p className="text-white mt-2">
                        <span className="capitalize">{alert.object_type}</span> detected in{' '}
                        <span className="font-medium">{alert.zone_id || 'restricted zone'}</span>
                      </p>
                      <div className="mt-3 grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                        <div>
                          <p className="text-slate-400">Camera</p>
                          <p className="text-white">{alert.camera_id}</p>
                        </div>
                        <div>
                          <p className="text-slate-400">Tracking ID</p>
                          <p className="text-white">{alert.tracking_id || 'N/A'}</p>
                        </div>
                        <div>
                          <p className="text-slate-400">Confidence</p>
                          <p className="text-white">
                            {alert.confidence ? `${(alert.confidence * 100).toFixed(0)}%` : 'N/A'}
                          </p>
                        </div>
                        <div>
                          <p className="text-slate-400">Time</p>
                          <p className="text-white">
                            {new Date(alert.timestamp).toLocaleTimeString()}
                          </p>
                        </div>
                      </div>
                    </div>
                  </div>

                  <div className="flex space-x-2">
                    <button
                      onClick={() => handleAcknowledge(alert.event_id)}
                      className="flex items-center px-4 py-2 bg-warning-500 text-black rounded-lg hover:bg-warning-600 transition-colors"
                    >
                      <CheckCircle className="w-4 h-4 mr-2" />
                      Acknowledge
                    </button>
                    <button
                      onClick={() => handleResolve(alert.event_id)}
                      className="flex items-center px-4 py-2 bg-success-600 text-white rounded-lg hover:bg-success-700 transition-colors"
                    >
                      <CheckCircle className="w-4 h-4 mr-2" />
                      Resolve
                    </button>
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
