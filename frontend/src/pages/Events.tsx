import { useState, useEffect } from 'react'
import { AlertTriangle, Search, Filter, Eye, CheckCircle, XCircle } from 'lucide-react'
import { eventsApi } from '../services/api'
import type { Event } from '../types'

export default function Events() {
  const [events, setEvents] = useState<Event[]>([])
  const [loading, setLoading] = useState(true)
  const [filters, setFilters] = useState({
    status: '',
    severity: '',
    event_type: '',
  })
  const [selectedEvent, setSelectedEvent] = useState<Event | null>(null)

  useEffect(() => {
    fetchEvents()
  }, [filters])

  const fetchEvents = async () => {
    setLoading(true)
    try {
      const response = await eventsApi.getAll({
        ...filters,
        limit: 100,
      })
      setEvents(response.data)
    } catch (error) {
      console.error('Error fetching events:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleAcknowledge = async (eventId: string) => {
    try {
      await eventsApi.acknowledge(eventId, { acknowledged_by: 'operator' })
      fetchEvents()
    } catch (error) {
      console.error('Error acknowledging event:', error)
    }
  }

  const handleResolve = async (eventId: string) => {
    try {
      await eventsApi.resolve(eventId, { resolved_by: 'operator' })
      fetchEvents()
    } catch (error) {
      console.error('Error resolving event:', error)
    }
  }

  const handleFalsePositive = async (eventId: string) => {
    try {
      await eventsApi.markFalsePositive(eventId, { resolved_by: 'operator' })
      fetchEvents()
    } catch (error) {
      console.error('Error marking false positive:', error)
    }
  }

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical':
        return 'bg-danger-500/20 text-danger-400 border-danger-500'
      case 'high':
        return 'bg-warning-500/20 text-warning-400 border-warning-500'
      case 'medium':
        return 'bg-primary-500/20 text-primary-400 border-primary-500'
      default:
        return 'bg-slate-500/20 text-slate-400 border-slate-500'
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'NEW':
        return 'bg-danger-500 text-white'
      case 'ACKNOWLEDGED':
        return 'bg-warning-500 text-black'
      case 'RESOLVED':
        return 'bg-success-500 text-white'
      case 'FALSE_POSITIVE':
        return 'bg-slate-500 text-white'
      default:
        return 'bg-slate-500 text-white'
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-white">Events</h1>
      </div>

      {/* Filters */}
      <div className="bg-slate-700 rounded-lg p-4">
        <div className="flex items-center space-x-4">
          <Filter className="w-5 h-5 text-slate-400" />
          <select
            value={filters.status}
            onChange={(e) => setFilters({ ...filters, status: e.target.value })}
            className="px-4 py-2 bg-slate-600 border border-slate-500 rounded-lg text-white focus:outline-none focus:border-primary-500"
          >
            <option value="">All Status</option>
            <option value="NEW">New</option>
            <option value="ACKNOWLEDGED">Acknowledged</option>
            <option value="RESOLVED">Resolved</option>
            <option value="FALSE_POSITIVE">False Positive</option>
          </select>
          <select
            value={filters.severity}
            onChange={(e) => setFilters({ ...filters, severity: e.target.value })}
            className="px-4 py-2 bg-slate-600 border border-slate-500 rounded-lg text-white focus:outline-none focus:border-primary-500"
          >
            <option value="">All Severity</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>
          <select
            value={filters.event_type}
            onChange={(e) => setFilters({ ...filters, event_type: e.target.value })}
            className="px-4 py-2 bg-slate-600 border border-slate-500 rounded-lg text-white focus:outline-none focus:border-primary-500"
          >
            <option value="">All Types</option>
            <option value="INTRUSION">Intrusion</option>
            <option value="LOITERING">Loitering</option>
          </select>
        </div>
      </div>

      {/* Events Table */}
      {loading ? (
        <div className="text-center py-12">
          <p className="text-slate-400">Loading events...</p>
        </div>
      ) : events.length === 0 ? (
        <div className="bg-slate-700 rounded-lg p-12 text-center">
          <AlertTriangle className="w-16 h-16 text-slate-500 mx-auto mb-4" />
          <p className="text-slate-400">No events found</p>
        </div>
      ) : (
        <div className="bg-slate-700 rounded-lg overflow-hidden">
          <table className="w-full">
            <thead>
              <tr className="bg-slate-600">
                <th className="px-4 py-3 text-left text-sm font-medium text-slate-300">Event ID</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-slate-300">Type</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-slate-300">Camera</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-slate-300">Object</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-slate-300">Zone</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-slate-300">Severity</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-slate-300">Status</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-slate-300">Time</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-slate-300">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-600">
              {events.map((event) => (
                <tr key={event.event_id} className="hover:bg-slate-600/50">
                  <td className="px-4 py-3 text-white font-mono text-sm">{event.event_id}</td>
                  <td className="px-4 py-3 text-white">{event.event_type}</td>
                  <td className="px-4 py-3 text-slate-300">{event.camera_id}</td>
                  <td className="px-4 py-3 text-slate-300">{event.object_type}</td>
                  <td className="px-4 py-3 text-slate-300">{event.zone_id || '-'}</td>
                  <td className="px-4 py-3">
                    <span className={`text-xs px-2 py-1 rounded border ${getSeverityColor(event.severity)}`}>
                      {event.severity}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    <span className={`text-xs px-2 py-1 rounded ${getStatusColor(event.status)}`}>
                      {event.status}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-slate-400 text-sm">
                    {new Date(event.timestamp).toLocaleString()}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex space-x-2">
                      <button
                        onClick={() => setSelectedEvent(event)}
                        className="p-1 text-slate-400 hover:text-white hover:bg-slate-500 rounded"
                        title="View Details"
                      >
                        <Eye className="w-4 h-4" />
                      </button>
                      {event.status === 'NEW' && (
                        <button
                          onClick={() => handleAcknowledge(event.event_id)}
                          className="p-1 text-slate-400 hover:text-warning-400 hover:bg-slate-500 rounded"
                          title="Acknowledge"
                        >
                          <CheckCircle className="w-4 h-4" />
                        </button>
                      )}
                      {(event.status === 'NEW' || event.status === 'ACKNOWLEDGED') && (
                        <>
                          <button
                            onClick={() => handleResolve(event.event_id)}
                            className="p-1 text-slate-400 hover:text-success-400 hover:bg-slate-500 rounded"
                            title="Resolve"
                          >
                            <CheckCircle className="w-4 h-4" />
                          </button>
                          <button
                            onClick={() => handleFalsePositive(event.event_id)}
                            className="p-1 text-slate-400 hover:text-danger-400 hover:bg-slate-500 rounded"
                            title="Mark False Positive"
                          >
                            <XCircle className="w-4 h-4" />
                          </button>
                        </>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Event Detail Modal */}
      {selectedEvent && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-slate-800 rounded-lg p-6 max-w-2xl w-full mx-4">
            <div className="flex justify-between items-start mb-4">
              <h2 className="text-xl font-bold text-white">Event Details</h2>
              <button
                onClick={() => setSelectedEvent(null)}
                className="text-slate-400 hover:text-white"
              >
                ✕
              </button>
            </div>
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-slate-400 text-sm">Event ID</p>
                  <p className="text-white">{selectedEvent.event_id}</p>
                </div>
                <div>
                  <p className="text-slate-400 text-sm">Type</p>
                  <p className="text-white">{selectedEvent.event_type}</p>
                </div>
                <div>
                  <p className="text-slate-400 text-sm">Camera</p>
                  <p className="text-white">{selectedEvent.camera_id}</p>
                </div>
                <div>
                  <p className="text-slate-400 text-sm">Zone</p>
                  <p className="text-white">{selectedEvent.zone_id || 'N/A'}</p>
                </div>
                <div>
                  <p className="text-slate-400 text-sm">Object Type</p>
                  <p className="text-white">{selectedEvent.object_type}</p>
                </div>
                <div>
                  <p className="text-slate-400 text-sm">Tracking ID</p>
                  <p className="text-white">{selectedEvent.tracking_id || 'N/A'}</p>
                </div>
                <div>
                  <p className="text-slate-400 text-sm">Confidence</p>
                  <p className="text-white">
                    {selectedEvent.confidence ? `${(selectedEvent.confidence * 100).toFixed(1)}%` : 'N/A'}
                  </p>
                </div>
                <div>
                  <p className="text-slate-400 text-sm">Severity</p>
                  <span className={`text-xs px-2 py-1 rounded border ${getSeverityColor(selectedEvent.severity)}`}>
                    {selectedEvent.severity}
                  </span>
                </div>
                <div>
                  <p className="text-slate-400 text-sm">Status</p>
                  <span className={`text-xs px-2 py-1 rounded ${getStatusColor(selectedEvent.status)}`}>
                    {selectedEvent.status}
                  </span>
                </div>
                <div>
                  <p className="text-slate-400 text-sm">Timestamp</p>
                  <p className="text-white">{new Date(selectedEvent.timestamp).toLocaleString()}</p>
                </div>
              </div>

              {/* Evidence Snapshot */}
              {selectedEvent.snapshot_path && (
                <div>
                  <p className="text-slate-400 text-sm mb-2">Evidence</p>
                  <div className="bg-slate-700 rounded-lg p-4">
                    <p className="text-slate-500 text-sm">Snapshot: {selectedEvent.snapshot_path}</p>
                  </div>
                </div>
              )}

              <div className="flex justify-end space-x-3 pt-4 border-t border-slate-600">
                {selectedEvent.status === 'NEW' && (
                  <button
                    onClick={() => {
                      handleAcknowledge(selectedEvent.event_id)
                      setSelectedEvent(null)
                    }}
                    className="px-4 py-2 bg-warning-500 text-black rounded-lg hover:bg-warning-600 transition-colors"
                  >
                    Acknowledge
                  </button>
                )}
                <button
                  onClick={() => setSelectedEvent(null)}
                  className="px-4 py-2 bg-slate-600 text-white rounded-lg hover:bg-slate-500 transition-colors"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
