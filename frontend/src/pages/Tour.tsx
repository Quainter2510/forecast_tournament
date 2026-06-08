import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { matchesApi, predictionsApi } from '../api/endpoints'
import { formatDate, formatTime, isKickoffPassed } from '../utils/dates'
import Countdown from '../components/Countdown'

export default function Tour() {
  const { date } = useParams<{ date: string }>()

  const { data: matches, isLoading } = useQuery({
    queryKey: ['matches', date],
    queryFn: () => matchesApi.getByDate(date!),
    refetchInterval: 30_000,
  })

  const { data: tourPoints } = useQuery({
    queryKey: ['tour-points', date],
    queryFn: () => predictionsApi.tourPoints(date!),
  })

  if (isLoading) return <div className="text-center py-12 text-gray-400">Загрузка матчей...</div>

  return (
    <div className="max-w-2xl mx-auto space-y-4 pb-20 md:pb-0">
      <div className="flex items-center justify-between">
        <div>
          <Link to="/" className="text-blue-600 text-sm hover:underline">← Назад</Link>
          <h1 className="text-xl font-bold text-gray-900 mt-1">
            {date ? formatDate(date) : ''} · {matches?.length ?? 0} матча
          </h1>
        </div>
        {tourPoints && (
          <div className="text-right">
            <p className="text-2xl font-bold text-blue-600">{tourPoints.points}</p>
            <p className="text-xs text-gray-400">очков за тур</p>
          </div>
        )}
      </div>

      {matches?.map((match: any) => {
        const kickoffPassed = isKickoffPassed(match.kickoff_at)
        const hasResult = match.home_score_ft !== null

        return (
          <div key={match.id} className="card space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">{match.stage}</span>
              <span className="text-xs text-gray-500">{formatTime(match.kickoff_at)}</span>
            </div>

            <div className="flex items-center gap-4">
              <span className="flex-1 text-right font-semibold text-gray-800">{match.home_team}</span>
              <div className="text-center min-w-[60px]">
                {hasResult ? (
                  <span className="text-xl font-bold text-gray-900">
                    {match.home_score_ft}:{match.away_score_ft}
                  </span>
                ) : kickoffPassed ? (
                  <span className="text-orange-500 text-sm">Идёт</span>
                ) : (
                  <div>
                    <span className="text-gray-400 text-sm">vs</span>
                    <div className="mt-0.5">
                      <Countdown kickoffAt={match.kickoff_at} />
                    </div>
                  </div>
                )}
              </div>
              <span className="flex-1 font-semibold text-gray-800">{match.away_team}</span>
            </div>

            {match.my_prediction && (
              <div className="text-center text-sm text-gray-500">
                Мой прогноз:{' '}
                <span className="font-semibold text-gray-700">
                  {match.my_prediction.predicted_home}:{match.my_prediction.predicted_away}
                </span>
                {match.my_prediction.points_awarded !== null && (
                  <span className="ml-2 text-blue-600 font-bold">
                    +{match.my_prediction.points_awarded} очков
                  </span>
                )}
              </div>
            )}

            <div className="flex gap-2">
              {!kickoffPassed && (
                <Link
                  to={`/match/${match.id}/predict`}
                  className="btn-primary flex-1 text-center text-sm"
                >
                  {match.my_prediction ? 'Изменить прогноз' : 'Сделать прогноз'}
                </Link>
              )}
              {kickoffPassed && (
                <Link
                  to={`/match/${match.id}/predictions`}
                  className="btn-secondary flex-1 text-center text-sm"
                >
                  Прогнозы участников
                </Link>
              )}
            </div>
          </div>
        )
      })}

      {(!matches || matches.length === 0) && (
        <div className="text-center py-12 text-gray-400">Матчи на эту дату не найдены</div>
      )}
    </div>
  )
}
