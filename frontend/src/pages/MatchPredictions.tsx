import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { matchesApi } from '../api/endpoints'

export default function MatchPredictions() {
  const { id } = useParams<{ id: string }>()

  const { data: predictions, isLoading } = useQuery({
    queryKey: ['match-predictions', id],
    queryFn: () => matchesApi.getPredictions(id!),
    refetchInterval: 30_000,
  })

  const { data: match } = useQuery({
    queryKey: ['match', id],
    queryFn: () => matchesApi.getById(id!),
  })

  return (
    <div className="max-w-2xl mx-auto space-y-4 pb-20 md:pb-0">
      <div>
        <Link to={match ? `/tour/${match.match_date}` : '/'} className="text-blue-600 text-sm hover:underline">
          ← Назад
        </Link>
        <h1 className="text-xl font-bold text-gray-900 mt-1">
          Прогнозы участников
          {match && (
            <span className="text-base font-normal text-gray-500 ml-2">
              {match.home_team} — {match.away_team}
            </span>
          )}
        </h1>
        {match?.home_score_ft !== null && match?.home_score_ft !== undefined && (
          <p className="text-sm text-gray-500 mt-1">
            Результат: <span className="font-bold">{match.home_score_ft}:{match.away_score_ft}</span>
          </p>
        )}
      </div>

      {isLoading ? (
        <div className="text-center py-12 text-gray-400">Загрузка...</div>
      ) : (
        <div className="card p-0 overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-xs text-gray-400 border-b border-gray-100 bg-gray-50">
                <th className="px-4 py-3">Игрок</th>
                <th className="px-4 py-3 text-center">Прогноз</th>
                <th className="px-4 py-3 text-right">Очки</th>
              </tr>
            </thead>
            <tbody>
              {(predictions ?? []).map((p: any) => (
                <tr
                  key={p.user_id}
                  className={`border-b border-gray-50 ${p.is_me ? 'bg-blue-50 font-semibold' : ''}`}
                >
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2">
                      {p.avatar_url ? (
                        <img src={p.avatar_url} className="w-6 h-6 rounded-full" alt="" />
                      ) : (
                        <div className="w-6 h-6 rounded-full bg-gray-100 flex items-center justify-center text-xs">
                          {p.nickname[0]}
                        </div>
                      )}
                      <span className={p.is_me ? 'text-blue-700' : ''}>{p.nickname}</span>
                    </div>
                  </td>
                  <td className="px-4 py-3 text-center font-bold text-gray-800">
                    {p.predicted_home}:{p.predicted_away}
                  </td>
                  <td className="px-4 py-3 text-right">
                    {p.points_awarded !== null && p.points_awarded !== undefined ? (
                      <span className={`font-bold ${p.points_awarded > 0 ? 'text-blue-600' : 'text-gray-400'}`}>
                        +{p.points_awarded}
                      </span>
                    ) : (
                      <span className="text-gray-300">—</span>
                    )}
                  </td>
                </tr>
              ))}
              {(!predictions || predictions.length === 0) && (
                <tr>
                  <td colSpan={3} className="px-4 py-8 text-center text-gray-400">
                    Нет прогнозов
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
