import { useState, useEffect } from 'react'
import { Plus, Video, Edit, Trash2, RefreshCw } from 'lucide-react'
import { camerasApi } from '../services/api'
import type { Camera } from '../types'

export default function Cameras() {
  const [cameras, setCameras] = useState<Camera[]>([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [formData, setFormData] = useState({
    name: '',
    location: '',
    stream_url: '',
  })

  useEffect(() => {
    fetchCameras()
  }, [])

  const fetchCameras = async () => {
    setLoading(true)
    try {
      const response = await camerasApi.getAll()
      setCameras(response.data)
    } catch (error) {
      console.error('Error fetching cameras:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await camerasApi.create(formData)
      setShowForm(false)
      setFormData({ name: '', location: '', stream_url: '' })
      fetchCameras()
    } catch (error) {
      console.error('Error creating camera:', error)
    }
  }

  const handleDelete = async (id: string) => {
    if (!confirm('Are you sure you want to delete this camera?')) return
    try {
      await camerasApi.delete(id)
      fetchCameras()
    } catch (error) {
      console.error('Error deleting camera:', error)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-white">Cameras</h1>
        <div className="flex space-x-3">
          <button
            onClick={fetchCameras}
            className="flex items-center px-4 py-2 bg-slate-700 text-white rounded-lg hover:bg-slate-600 transition-colors"
          >
            <RefreshCw className="w-4 h-4 mr-2" />
            Refresh
          </button>
          <button
            onClick={() => setShowForm(!showForm)}
            className="flex items-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
          >
            <Plus className="w-4 h-4 mr-2" />
            Add Camera
          </button>
        </div>
      </div>

      {/* Add Camera Form */}
      {showForm && (
        <div className="bg-slate-700 rounded-lg p-6">
          <h2 className="text-lg font-semibold text-white mb-4">Add New Camera</h2>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm text-slate-400 mb-1">Camera Name</label>
              <input
                type="text"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                className="w-full px-4 py-2 bg-slate-600 border border-slate-500 rounded-lg text-white focus:outline-none focus:border-primary-500"
                required
              />
            </div>
            <div>
              <label className="block text-sm text-slate-400 mb-1">Location</label>
              <input
                type="text"
                value={formData.location}
                onChange={(e) => setFormData({ ...formData, location: e.target.value })}
                className="w-full px-4 py-2 bg-slate-600 border border-slate-500 rounded-lg text-white focus:outline-none focus:border-primary-500"
              />
            </div>
            <div>
              <label className="block text-sm text-slate-400 mb-1">Stream URL (RTSP)</label>
              <input
                type="text"
                value={formData.stream_url}
                onChange={(e) => setFormData({ ...formData, stream_url: e.target.value })}
                placeholder="rtsp://username:password@ip:554/stream"
                className="w-full px-4 py-2 bg-slate-600 border border-slate-500 rounded-lg text-white focus:outline-none focus:border-primary-500"
                required
              />
            </div>
            <div className="flex space-x-3">
              <button
                type="submit"
                className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
              >
                Add Camera
              </button>
              <button
                type="button"
                onClick={() => setShowForm(false)}
                className="px-4 py-2 bg-slate-600 text-white rounded-lg hover:bg-slate-500 transition-colors"
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Camera Grid */}
      {loading ? (
        <div className="text-center py-12">
          <p className="text-slate-400">Loading cameras...</p>
        </div>
      ) : cameras.length === 0 ? (
        <div className="bg-slate-700 rounded-lg p-12 text-center">
          <Video className="w-16 h-16 text-slate-500 mx-auto mb-4" />
          <p className="text-slate-400">No cameras configured</p>
          <p className="text-sm text-slate-500 mt-2">
            Click "Add Camera" to configure your first camera
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {cameras.map((camera) => (
            <div
              key={camera.id}
              className="bg-slate-700 rounded-lg overflow-hidden"
            >
              {/* Video Preview Placeholder */}
              <div className="aspect-video bg-slate-800 flex items-center justify-center">
                <div className="text-center">
                  <Video className="w-12 h-12 text-slate-500 mx-auto mb-2" />
                  <p className="text-slate-500 text-sm">Video Preview</p>
                </div>
              </div>

              {/* Camera Info */}
              <div className="p-4">
                <div className="flex justify-between items-start mb-2">
                  <h3 className="font-semibold text-white">{camera.name}</h3>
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
                <p className="text-sm text-slate-400 mb-4">
                  {camera.location || 'No location set'}
                </p>
                <div className="flex justify-end space-x-2">
                  <button className="p-2 text-slate-400 hover:text-white hover:bg-slate-600 rounded transition-colors">
                    <Edit className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => handleDelete(camera.id)}
                    className="p-2 text-slate-400 hover:text-danger-400 hover:bg-slate-600 rounded transition-colors"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
