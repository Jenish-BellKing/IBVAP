import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  Video,
  MapPin,
  AlertTriangle,
  Bell,
  Shield
} from 'lucide-react'

const navItems = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/cameras', icon: Video, label: 'Cameras' },
  { to: '/zones', icon: MapPin, label: 'Zones' },
  { to: '/events', icon: AlertTriangle, label: 'Events' },
  { to: '/alerts', icon: Bell, label: 'Alerts' },
]

export default function Sidebar() {
  return (
    <aside className="w-64 bg-slate-900 border-r border-slate-700 flex flex-col">
      {/* Logo */}
      <div className="h-16 flex items-center px-6 border-b border-slate-700">
        <Shield className="w-8 h-8 text-primary-500 mr-3" />
        <div>
          <h1 className="text-lg font-bold text-white">IBVAP</h1>
          <p className="text-xs text-slate-400">Border Surveillance</p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-4 py-6 space-y-2">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === '/'}
            className={({ isActive }) =>
              `flex items-center px-4 py-3 rounded-lg transition-colors ${
                isActive
                  ? 'bg-primary-600 text-white'
                  : 'text-slate-300 hover:bg-slate-800 hover:text-white'
              }`
            }
          >
            <item.icon className="w-5 h-5 mr-3" />
            <span className="font-medium">{item.label}</span>
          </NavLink>
        ))}
      </nav>

      {/* Footer */}
      <div className="p-4 border-t border-slate-700">
        <p className="text-xs text-slate-500 text-center">
          Tier 1 MVP v1.0.0
        </p>
      </div>
    </aside>
  )
}
