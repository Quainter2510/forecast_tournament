import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/auth'
import { authApi } from '../api/endpoints'

export default function SetupProfile() {
  const { user, setUser, setNewUser } = useAuthStore()
  const navigate = useNavigate()
  const [nickname, setNickname] = useState(user?.nickname || '')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (nickname.length < 3 || nickname.length > 24) {
      setError('Никнейм: 3–24 символа')
      return
    }
    setLoading(true)
    setError('')
    try {
      const updated = await authApi.updateNickname(nickname)
      setUser(updated)
      setNewUser(false)
      navigate('/join', { replace: true })
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Никнейм уже занят')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-600 to-blue-800 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-sm p-8">
        <div className="text-center mb-6">
          <div className="text-4xl mb-2">👤</div>
          <h1 className="text-xl font-bold text-gray-900">Придумайте никнейм</h1>
          <p className="text-gray-500 text-sm mt-1">Так вас будут видеть другие участники</p>
        </div>
        <form onSubmit={handleSubmit} className="space-y-4">
          <input
            type="text"
            className="input"
            placeholder="Никнейм (3–24 символа)"
            value={nickname}
            onChange={e => setNickname(e.target.value)}
            minLength={3}
            maxLength={24}
            autoFocus
          />
          {error && <p className="text-red-500 text-sm">{error}</p>}
          <button type="submit" disabled={loading} className="btn-primary w-full">
            {loading ? 'Сохранение...' : 'Продолжить'}
          </button>
        </form>
      </div>
    </div>
  )
}
