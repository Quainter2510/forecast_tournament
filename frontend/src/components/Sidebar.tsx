import { useState } from 'react'
import { Link, useNavigate, useLocation } from 'react-router-dom'
import { useAuthStore, isAdmin } from '../store/auth'
import { authApi } from '../api/endpoints'

export default function Sidebar() {
  const { user, logout } = useAuthStore()
  const navigate = useNavigate()
  const location = useLocation()
  const [menuOpen, setMenuOpen] = useState(false)
  const [collapsed, setCollapsed] = useState(false)

  const handleLogout = async () => {
    try { await authApi.logout() } catch {}
    logout()
    navigate('/login')
  }

  const navItem = (to: string, label: string, icon: string) => (
    <Link
      to={to}
      className={`flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
        location.pathname === to
          ? 'bg-blue-50 text-blue-700'
          : 'text-gray-600 hover:bg-gray-100'
      }`}
      onClick={() => setMenuOpen(false)}
    >
      <span className="text-lg">{icon}</span>
      {!collapsed && <span>{label}</span>}
    </Link>
  )

  return (
    <>
      {/* Desktop sidebar */}
      <aside
        className={`hidden md:flex flex-col border-r border-gray-200 bg-white transition-all duration-200 ${
          collapsed ? 'w-16' : 'w-56'
        }`}
      >
        <div className="flex items-center justify-between px-4 py-4 border-b border-gray-100">
          {!collapsed && (
            <span className="font-bold text-gray-800 text-sm">⚽ ЧМ-2026</span>
          )}
          <button
            onClick={() => setCollapsed(!collapsed)}
            className="text-gray-400 hover:text-gray-600 p-1 rounded"
          >
            {collapsed ? '→' : '←'}
          </button>
        </div>

        <nav className="flex-1 p-2 space-y-1">
          {navItem('/', 'Турнир', '🏆')}
          {navItem('/profile', 'Профиль', '👤')}
          {isAdmin(user) && (
            <>
              <div className={`text-xs text-gray-400 px-3 pt-3 pb-1 ${collapsed ? 'hidden' : ''}`}>
                Администратор
              </div>
              {navItem('/admin/matches', 'Матчи', '⚽')}
              {navItem('/admin/members', 'Участники', '👥')}
              {navItem('/admin/special', 'Спецпрогнозы', '🎯')}
              {navItem('/admin/settings', 'Настройки', '⚙️')}
            </>
          )}
        </nav>

        {/* User section */}
        <div className="border-t border-gray-100 p-2">
          <button
            onClick={() => setMenuOpen(!menuOpen)}
            className="flex items-center gap-2 w-full px-2 py-2 rounded-lg hover:bg-gray-50 transition-colors"
          >
            {user?.avatar_url ? (
              <img src={user.avatar_url} className="w-7 h-7 rounded-full" alt="" />
            ) : (
              <div className="w-7 h-7 rounded-full bg-blue-100 flex items-center justify-center text-xs font-bold text-blue-600">
                {user?.nickname?.[0]?.toUpperCase()}
              </div>
            )}
            {!collapsed && (
              <span className="text-sm font-medium text-gray-700 truncate flex-1 text-left">
                {user?.nickname}
              </span>
            )}
          </button>
          {menuOpen && (
            <div className="mt-1 bg-white border border-gray-200 rounded-lg shadow-lg overflow-hidden">
              <Link
                to="/profile"
                className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-50"
                onClick={() => setMenuOpen(false)}
              >
                Профиль
              </Link>
              <button
                onClick={handleLogout}
                className="block w-full text-left px-4 py-2 text-sm text-red-600 hover:bg-red-50"
              >
                Выйти
              </button>
            </div>
          )}
        </div>
      </aside>

      {/* Mobile bottom nav */}
      <div className="md:hidden fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 flex z-50">
        <Link to="/" className="flex-1 flex flex-col items-center py-2 text-xs text-gray-600">
          <span className="text-xl">🏆</span>
          <span>Турнир</span>
        </Link>
        <Link to="/profile" className="flex-1 flex flex-col items-center py-2 text-xs text-gray-600">
          <span className="text-xl">👤</span>
          <span>Профиль</span>
        </Link>
        {isAdmin(user) && (
          <Link to="/admin/matches" className="flex-1 flex flex-col items-center py-2 text-xs text-gray-600">
            <span className="text-xl">⚙️</span>
            <span>Админ</span>
          </Link>
        )}
      </div>
    </>
  )
}
