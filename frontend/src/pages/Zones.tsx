import { useState, useEffect } from 'react'
import { Plus, MapPin, Edit, Trash2 } from 'lucide-react'
import { zonesApi, camerasApi } from '../services/api'
import type { Zone, Camera } from '../types'

export default function Zones() {
  const [zones, setZones] = useState<Zone[]>([])
  const [cameras, setCameras] = useState<Camera[]>([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [formData, setFormData] = useState({
    name: '',
    camera_id: '',
    zone_type: 'restricted',
    polygon: '[]',
  })

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    setLoading(true)
    try {
      const [zonesRes, camerasRes] = await Promise.all([
        zonesApi.getAll(),
        camerasApi.getAll(),
      ])
      setZones(zonesRes.data)
      setCameras(camerasRes.data)
    } catch (error) {
      console.error('Error fetching data:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      const polygon = JSON.parse(formData.polygon)
      await zonesApi.create({
        name: formData.name,
        camera_id: formData.camera_id,
        zone_type: formData.zone_type,
        polygon,
      })
      setShowForm(false)
      setFormData({ name: '', camera_id: '', zone_type: 'restricted', polygon: '[]' })
      fetchData()
    } catch (error) {
      console.error('Error creating zone:', error)
      alert('Invalid polygon format. Please enter valid JSON array of coordinates.')
    }
  }

  const handleDelete = async (id: string) => {
    if (!confirm('Are you sure you want to delete this zone?')) return
    try {
      await zonesApi.delete(id)
      fetchData()
    } catch (error) {
      console.error('Error deleting zone:', error)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-white">Virtual Zones</h1>
        <button
          onClick={() => setShowForm(!showForm)}
          className="flex items-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
        >
          <Plus className="w-4 h-4 mr-2" />
          Add Zone
        </button>
      </div>

      {/* Add Zone Form */}
      {showForm && (
        <div className="bg-slate-700 rounded-lg p-6">
          <h2 className="text-lg font-semibold text-white mb-4">Add New Zone</h2>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm text-slate-400 mb-1">Zone Name</label>
              <input
                type="text"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                className="w-full px-4 py-2 bg-slate-600 border border-slate-500 rounded-lg text-white focus:outline-none focus:border-primary-500"
                required
              />
            </div>
            <div>
              <label className="block text-sm text-slate-400 mb-1">Camera</label>
              <select
                value={formData.camera_id}
                onChange={(e) => setFormData({ ...formData, camera_id: e.target.value })}
                className="w-full px-4 py-2 bg-slate-600 border border-slate-500 rounded-lg text-white focus:outline-none focus:border-primary-500"
                required
              >
                <option value="">Select Camera</option>
                {cameras.map((camera) => (
                  <option key={camera.id} value={camera.id}>
                    {camera.name}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm text-slate-400 mb-1">Zone Type</label>
              <select
                value={formData.zone_type}
                onChange={(e) => setFormData({ ...formData, zone_type: e.target.value })}
                className="w-full px-4 py-2 bg-slate-600 border border-slate-500 rounded-lg text-white focus:outline-none focus:border-primary-500"
              >
                <option value="restricted">Restricted</option>
                <option value="fence">Virtual Fence</option>
                <option value="safe">Safe Zone</option>
              </select>
            </div>
            <div>
              <label className="block text-sm text-slate-400 mb-1">
                Polygon Coordinates (JSON)
              </label>
              <textarea
                value={formData.polygon}
                onChange={(e) => setFormData({ ...formData, polygon: e.target.value })}
                placeholder='[[100, 100], [300, 100], [300, 400], [100, 400]]'
                className="w-full px-4 py-2 bg-slate-600 border border-slate-500 rounded-lg text-white focus:outline-none focus:border-primary-500 font-mono text-sm"
                rows={3}
              />
              <p className="text-xs text-slate-500 mt-1">
                Enter polygon vertices as JSON array of [x, y] coordinates
              </p>
            </div>
            <div className="flex space-x-3">
              <button
                type="submit"
                className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
              >
                Add Zone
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

      {/* Zones Grid */}
      {loading ? (
        <div className="text-center py-12">
          <p className="text-slate-400">Loading zones...</p>
        </div>
      ) : zones.length === 0 ? (
        <div className="bg-slate-700 rounded-lg p-12 text-center">
          <MapPin className="w-16 h-16 text-slate-500 mx-auto mb-4" />
          <p className="text-slate-400">No zones configured</p>
          <p className="text-sm text-slate-500 mt-2">
            Click "Add Zone" to create your first restricted zone
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {zones.map((zone) => (
            <div
              key={zone.id}
              className="bg-slate-700 rounded-lg p-6"
            >
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="font-semibold text-white">{zone.name}</h3>
                  <p className="text-sm text-slate-400">ID: {zone.id}</p>
                </div>
                <span
                  className={`text-xs px-2 py-1 rounded ${
                    zone.zone_type === 'restricted'
                      ? 'bg-danger-500/20 text-danger-400'
                      : zone.zone_type === 'fence'
                      ? 'bg-warning-500/20 text-warning-400'
                      : 'bg-success-500/20 text-success-400'
                  }`}
                >
                  {zone.zone_type}
                </span>
              </div>

              <div className="space-y-2 text-sm text-slate-400">
                <p>Camera: {zone.camera_id}</p>
                <p>Vertices: {zone.polygon.length} points</p>
              </div>

              <div className="mt-4 pt-4 border-t border-slate-600 flex justify-end space-x-2">
                <button className="p-2 text-slate-400 hover:text-white hover:bg-slate-600 rounded transition-colors">
                  <Edit className="w-4 h-4" />
                </button>
                <button
                  onClick={() => handleDelete(zone.id)}
                  className="p-2 text-slate-400 hover:text-danger-400 hover:bg-slate-600 rounded transition-colors"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
