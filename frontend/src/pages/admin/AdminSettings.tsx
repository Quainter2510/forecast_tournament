import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { adminApi, matchesApi } from '../../api/endpoints'

export default function AdminSettings() {
  const qc = useQueryClient()
  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [pwError, setPwError] = useState('')
  const [pwDone, setPwDone] = useState(false)
  const [recalcDone, setRecalcDone] = useState(false)

  const passwordMutation = useMutation({
    mutationFn: () => adminApi.changePassword(newPassword),
    onSuccess: () => {
      setPwDone(true)
      setNewPassword('')
      setConfirmPassword('')
      setTimeout(() => setPwDone(false), 3000)
    },
    onError: (e: any) => setPwError(e.response?.data?.detail || 'Ошибка'),
  })

  const recalcMutation = useMutation({
    mutationFn: matchesApi.recalculate,
    onSuccess: () => {
      setRecalcDone(true)
      qc.invalidateQueries({ queryKey: ['leaderboard'] })
      setTimeout(() => setRecalcDone(false), 3000)
    },
  })

  const handlePwSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setPwError('')
    if (newPassword !== confirmPassword) { setPwError('Пароли не совпадают'); return }
    if (newPassword.length < 4) { setPwError('Минимум 4 символа'); return }
    passwordMutation.mutate()
  }

  return (
    <div className="max-w-2xl mx-auto space-y-6 pb-20 md:pb-0">
      <h1 className="text-xl font-bold text-gray-900">⚙️ Настройки турнира</h1>

      {/* Recalculate */}
      <div className="card space-y-3">
        <h2 className="font-semibold text-gray-700">Пересчёт очков</h2>
        <p className="text-sm text-gray-500">
          Принудительный глобальный пересчёт для всех завершённых матчей.
          Используйте если что-то пошло не так после автоматического пересчёта.
        </p>
        <button
          onClick={() => recalcMutation.mutate()}
          disabled={recalcMutation.isPending}
          className="btn-primary"
        >
          {recalcDone ? '✓ Пересчитано' : recalcMutation.isPending ? 'Пересчёт...' : 'Пересчитать все очки'}
        </button>
      </div>

      {/* Password change */}
      <div className="card space-y-4">
        <h2 className="font-semibold text-gray-700">Смена пароля турнира</h2>
        <form onSubmit={handlePwSubmit} className="space-y-3">
          <input
            type="password"
            className="input"
            placeholder="Новый пароль"
            value={newPassword}
            onChange={e => setNewPassword(e.target.value)}
            minLength={4}
          />
          <input
            type="password"
            className="input"
            placeholder="Подтвердите пароль"
            value={confirmPassword}
            onChange={e => setConfirmPassword(e.target.value)}
          />
          {pwError && <p className="text-red-500 text-sm">{pwError}</p>}
          <button
            type="submit"
            disabled={!newPassword || !confirmPassword || passwordMutation.isPending}
            className="btn-primary"
          >
            {pwDone ? '✓ Пароль изменён' : passwordMutation.isPending ? 'Сохранение...' : 'Сменить пароль'}
          </button>
        </form>
      </div>
    </div>
  )
}
