import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { leaderboardApi, specialApi } from '../api/endpoints'
import { useAuthStore, isAdmin } from '../store/auth'
import { formatDate } from '../utils/dates'
import LeaderboardTable from '../components/LeaderboardTable'
import SpecialPredictionBlock from '../components/SpecialPredictionBlock'
import { matchesApi } from '../api/endpoints'

export default function Tournament() {
  const { user } = useAuthStore()

  const { data: leaderboard, isLoading: lbLoading } = useQuery({
    queryKey: ['leaderboard'],
    queryFn: leaderboardApi.get,
    refetchInterval: 60_000,
  })

  const { data: days, isLoading: daysLoading } = useQuery({
    queryKey: ['match-days'],
    queryFn: matchesApi.getDays,
  })

  return (
    <div className="max-w-3xl mx-auto space-y-6 pb-20 md:pb-0">
      <h1 className="text-2xl font-bold text-gray-900">⚽ ЧМ-2026 — Турнир прогнозов</h1>

      {/* Special predictions */}
      <SpecialPredictionBlock />

      {/* Leaderboard */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-800 mb-4">🏆 Таблица участников</h2>
        {lbLoading ? (
          <div className="text-center py-8 text-gray-400">Загрузка...</div>
        ) : (
          <LeaderboardTable entries={leaderboard?.entries ?? []} />
        )}
      </div>

      {/* Match days */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-800 mb-4">📅 Матчи</h2>
        {daysLoading ? (
          <div className="text-center py-4 text-gray-400">Загрузка...</div>
        ) : (
          <div className="space-y-2">
            {(days ?? []).map((day: any) => (
              <Link
                key={day.date}
                to={`/tour/${day.date}`}
                className="flex items-center justify-between p-3 rounded-lg hover:bg-gray-50 transition-colors border border-gray-100"
              >
                <div>
                  <span className="font-medium text-gray-800">{formatDate(day.date)}</span>
                  <span className="text-sm text-gray-500 ml-2">{day.match_count} матча</span>
                </div>
                <div className="text-sm text-gray-500">
                  {day.my_predictions_count}/{day.match_count} прогнозов
                  <span className="ml-2 text-gray-400">›</span>
                </div>
              </Link>
            ))}
            {(days ?? []).length === 0 && (
              <p className="text-gray-400 text-sm text-center py-4">Матчи ещё не добавлены</p>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
