import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/auth'
import { authApi } from '../api/endpoints'

export default function Profile() {
  const { user, setUser, logout } = useAuthStore()
  const navigate = useNavigate()
  const [nickname, setNickname] = useState(user?.nickname || '')
  const [error, setError] = useState('')
  const [saved, setSaved] = useState(false)

  const mutation = useMutation({
    mutationFn: () => authApi.updateNickname(nickname),
    onSuccess: (data) => {
      setUser(data)
      setSaved(true)
      setTimeout(() => setSaved(false), 2000)
    },
    onError: (err: any) => {
      setError(err.response?.data?.detail || 'Никнейм уже занят')
    },
  })

  const handleLogout = async () => {
    try { await authApi.logout() } catch {}
    logout()
    navigate('/login')
  }

  const changed = nickname !== user?.nickname

  return (
    <div className="max-w-md mx-auto space-y-6 pb-20 md:pb-0">
      <h1 className="text-xl font-bold text-gray-900">Профиль</h1>

      <div className="card space-y-4">
        <div className="flex items-center gap-4">
          {user?.avatar_url ? (
            <img src={user.avatar_url} className="w-16 h-16 rounded-full" alt="" />
          ) : (
            <div className="w-16 h-16 rounded-full bg-blue-100 flex items-center justify-center text-2xl font-bold text-blue-600">
              {user?.nickname?.[0]?.toUpperCase()}
            </div>
          )}
          <div>
            <p className="font-bold text-gray-800">{user?.nickname}</p>
            <p className="text-sm text-gray-500">
              {user?.system_role === 'superadmin' ? '👑 Суперадмин' :
               user?.tournament_role === 'admin' ? '🔧 Администратор' : '🎮 Игрок'}
            </p>
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-600 mb-1">Никнейм</label>
          <input
            type="text"
            className="input"
            value={nickname}
            onChange={e => { setNickname(e.target.value); setError('') }}
            minLength={3}
            maxLength={24}
          />
          {error && <p className="text-red-500 text-sm mt-1">{error}</p>}
        </div>

        <button
          onClick={() => mutation.mutate()}
          disabled={!changed || mutation.isPending}
          className="btn-primary"
        >
          {saved ? '✓ Сохранено' : mutation.isPending ? 'Сохранение...' : 'Сохранить'}
        </button>
      </div>

      <div className="card">
        <h2 className="font-semibold text-gray-700 mb-3">Привязанные аккаунты</h2>
        <div className="flex gap-4">
          <span className="text-2xl" title="ВКонтакте">🔵</span>
          <span className="text-2xl" title="Telegram">✈️</span>
          <span className="text-2xl" title="Яндекс">🔴</span>
        </div>
        <p className="text-xs text-gray-400 mt-2">Управление провайдерами — в v2</p>
      </div>

      <button
        onClick={handleLogout}
        className="w-full py-3 rounded-xl border border-red-200 text-red-600 hover:bg-red-50 transition-colors font-medium"
      >
        Выйти из аккаунта
      </button>
    </div>
  )
}
