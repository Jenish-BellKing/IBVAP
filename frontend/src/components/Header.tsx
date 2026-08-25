import { useState, useEffect } from 'react'
import { Bell, Settings, User } from 'lucide-react'
import { eventsApi } from '../services/api'
import type { EventStats } from '../types'

export default function Header() {
  const [stats, setStats] = useState<EventStats | null>(null)
  const [currentTime, setCurrentTime] = useState(new Date())

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const response = await eventsApi.getStats()
        setStats(response.data)
      } catch (error) {
        console.error('Error fetching event stats:', error)
      }
    }

    fetchStats()
    const interval = setInterval(fetchStats, 30000) // Refresh every 30 seconds

    return () => clearInterval(interval)
  }, [])

  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(new Date())
    }, 1000)

    return () => clearInterval(timer)
  }, [])

  return (
    <header className="h-16 bg-slate-900 border-b border-slate-700 flex items-center justify-between px-6">
      {/* Time and Date */}
      <div className="text-slate-300">
        <span className="text-lg font-medium">
          {currentTime.toLocaleTimeString()}
        </span>
        <span className="ml-4 text-sm text-slate-400">
          {currentTime.toLocaleDateString('en-US', {
            weekday: 'long',
            year: 'numeric',
            month: 'long',
            day: 'numeric'
          })}
        </span>
      </div>

      {/* Stats */}
      <div className="flex items-center space-x-6">
        {stats && (
          <>
            <div className="flex items-center">
              <div className="w-3 h-3 rounded-full bg-danger-500 mr-2 animate-pulse" />
              <span className="text-slate-300">
                <span className="font-bold text-danger-400">{stats.new}</span> New
              </span>
            </div>
            <div className="flex items-center">
              <div className="w-3 h-3 rounded-full bg-warning-500 mr-2" />
              <span className="text-slate-300">
                <span className="font-bold text-warning-400">{stats.acknowledged}</span> Pending
              </span>
            </div>
          </>
        )}
      </div>

      {/* Actions */}
      <div className="flex items-center space-x-4">
        <button className="p-2 text-slate-400 hover:text-white hover:bg-slate-800 rounded-lg transition-colors relative">
          <Bell className="w-5 h-5" />
          {stats && stats.new > 0 && (
            <span className="absolute top-1 right-1 w-2 h-2 bg-danger-500 rounded-full" />
          )}
        </button>
        <button className="p-2 text-slate-400 hover:text-white hover:bg-slate-800 rounded-lg transition-colors">
          <Settings className="w-5 h-5" />
        </button>
        <button className="p-2 text-slate-400 hover:text-white hover:bg-slate-800 rounded-lg transition-colors">
          <User className="w-5 h-5" />
        </button>
      </div>
    </header>
  )
}
