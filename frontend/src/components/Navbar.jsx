import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  function handleLogout() {
    logout()
    navigate('/login')
  }

  return (
    <nav className="bg-white border-b border-slate-200 px-6 py-3 flex items-center justify-between">
      <div className="flex items-center gap-8">
        <span className="font-semibold text-brand-700 text-lg">📊 Sales Analytics</span>
        {user && (
          <div className="flex gap-4 text-sm">
            <Link to="/dashboard" className="text-slate-600 hover:text-brand-700">Dashboard</Link>
            <Link to="/upload" className="text-slate-600 hover:text-brand-700">Upload Data</Link>
          </div>
        )}
      </div>
      {user && (
        <div className="flex items-center gap-4 text-sm">
          <span className="text-slate-500">{user.full_name} ({user.role})</span>
          <button onClick={handleLogout} className="text-red-600 hover:text-red-800 font-medium">
            Log out
          </button>
        </div>
      )}
    </nav>
  )
}
