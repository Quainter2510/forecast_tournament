import { useEffect } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { useAuthStore } from '../store/auth'
import { authApi } from '../api/endpoints'

const API_BASE = '/api/v1'

export default function Login() {
  const { isLoggedIn, setAuth } = useAuthStore()
  const navigate = useNavigate()
  const [params] = useSearchParams()

  useEffect(() => {
    if (isLoggedIn) navigate('/', { replace: true })
  }, [isLoggedIn])

  // Handle OAuth callback token in URL (for redirect flows)
  useEffect(() => {
    const token = params.get('access_token')
    const isNew = params.get('is_new_user') === 'true'
    if (token) {
      authApi.me().then((user) => {
        setAuth(user, token, isNew)
        navigate(isNew ? '/setup-profile' : '/', { replace: true })
      })
    }
  }, [])

  // Telegram Widget callback
  useEffect(() => {
    ;(window as any).onTelegramAuth = async (data: object) => {
      const res = await authApi.telegramVerify(data)
      const user = await authApi.me()
      setAuth(user, res.access_token, res.is_new_user)
      navigate(res.is_new_user ? '/setup-profile' : '/', { replace: true })
    }
  }, [])

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-600 to-blue-800 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-sm p-8">
        <div className="text-center mb-8">
          <div className="text-5xl mb-3">⚽</div>
          <h1 className="text-2xl font-bold text-gray-900">ЧМ-2026 Прогнозы</h1>
          <p className="text-gray-500 text-sm mt-1">Войдите для участия в турнире</p>
        </div>

        <div className="space-y-3">
          <a
            href={`${API_BASE}/auth/vk/login`}
            className="flex items-center justify-center gap-3 w-full py-3 rounded-xl bg-blue-500 hover:bg-blue-600 text-white font-medium transition-colors"
          >
            <svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor">
              <path d="M15.07 2H8.93C3.33 2 2 3.33 2 8.93v6.14C2 20.67 3.33 22 8.93 22h6.14C20.67 22 22 20.67 22 15.07V8.93C22 3.33 20.67 2 15.07 2zm2.79 13.51h-1.58c-.6 0-.78-.48-1.86-1.57-.94-.91-1.35-.91-1.35 0v.91c0 .43-.14.66-1.28.66-1.88 0-3.97-1.14-5.44-3.26C4.52 9.7 4 7.84 4 7.3c0-.24.09-.47.48-.47h1.58c.36 0 .5.17.64.56.7 2.03 1.88 3.8 2.36 3.8.18 0 .27-.08.27-.54V8.76c-.06-1-.57-1.08-.57-1.44 0-.19.16-.39.42-.39h2.49c.3 0 .41.16.41.5v2.73c0 .3.13.41.23.41.18 0 .33-.11.66-.44 1.03-1.15 1.76-2.92 1.76-2.92.1-.2.27-.39.63-.39h1.58c.47 0 .57.24.47.54-.2.91-2.07 3.52-2.07 3.52-.16.27-.22.38 0 .68.16.22.7.68 1.06 1.09.65.76 1.16 1.4 1.29 1.84.14.44-.08.66-.52.66z"/>
            </svg>
            Войти через ВКонтакте
          </a>

          <a
            href={`${API_BASE}/auth/yandex/login`}
            className="flex items-center justify-center gap-3 w-full py-3 rounded-xl bg-red-500 hover:bg-red-600 text-white font-medium transition-colors"
          >
            <span className="text-lg font-bold">Я</span>
            Войти через Яндекс
          </a>

          {/* Telegram Login Widget */}
          <div className="flex justify-center">
            <script
              async
              src="https://telegram.org/js/telegram-widget.js?22"
              data-telegram-login={import.meta.env.VITE_TELEGRAM_BOT_USERNAME || 'YOUR_BOT'}
              data-size="large"
              data-onauth="onTelegramAuth(user)"
              data-request-access="write"
            />
          </div>
        </div>
      </div>
    </div>
  )
}
