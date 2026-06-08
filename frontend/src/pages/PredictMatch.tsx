import { useState, useEffect } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { matchesApi, predictionsApi } from '../api/endpoints'
import { formatDateTime, isKickoffPassed } from '../utils/dates'
import Countdown from '../components/Countdown'

function ScoreInput({ value, onChange, disabled }: {
  value: number; onChange: (v: number) => void; disabled?: boolean
}) {
  return (
    <input
      type="number"
      min={0}
      max={20}
      value={value}
      onChange={e => onChange(Math.min(20, Math.max(0, parseInt(e.target.value) || 0)))}
      disabled={disabled}
      className="w-16 h-16 text-center text-2xl font-bold border-2 border-gray-200 rounded-xl focus:border-blue-500 focus:outline-none disabled:bg-gray-50 disabled:text-gray-400"
    />
  )
}

export default function PredictMatch() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const qc = useQueryClient()

  const { data: match, isLoading } = useQuery({
    queryKey: ['match', id],
    queryFn: () => matchesApi.getById(id!),
  })

  const [home, setHome] = useState(0)
  const [away, setAway] = useState(0)
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    if (match?.my_prediction) {
      setHome(match.my_prediction.predicted_home)
      setAway(match.my_prediction.predicted_away)
    }
  }, [match])

  const mutation = useMutation({
    mutationFn: () => predictionsApi.saveBatch([{ match_id: id!, home, away }]),
    onSuccess: (data) => {
      if (data.results[0]?.status === 'saved') {
        qc.invalidateQueries({ queryKey: ['match', id] })
        qc.invalidateQueries({ queryKey: ['matches'] })
        setSaved(true)
        setTimeout(() => navigate(-1), 1000)
      }
    },
  })

  if (isLoading) return <div className="text-center py-12 text-gray-400">Загрузка...</div>
  if (!match) return <div className="text-center py-12 text-gray-400">Матч не найден</div>

  const kickoffPassed = isKickoffPassed(match.kickoff_at)

  return (
    <div className="max-w-md mx-auto space-y-6 pb-20 md:pb-0">
      <div>
        <Link to={`/tour/${match.match_date}`} className="text-blue-600 text-sm hover:underline">
          ← Назад
        </Link>
        <h1 className="text-xl font-bold text-gray-900 mt-1">Прогноз на матч</h1>
      </div>

      <div className="card">
        <div className="text-center space-y-4">
          <p className="text-sm text-gray-500">{formatDateTime(match.kickoff_at)}</p>
          <p className="text-xs text-gray-400">{match.stage}</p>

          <div className="flex items-center justify-center gap-6 py-4">
            <span className="text-lg font-bold text-gray-800 text-right w-28">{match.home_team}</span>
            <div className="flex items-center gap-3">
              <ScoreInput value={home} onChange={setHome} disabled={kickoffPassed} />
              <span className="text-2xl text-gray-300">:</span>
              <ScoreInput value={away} onChange={setAway} disabled={kickoffPassed} />
            </div>
            <span className="text-lg font-bold text-gray-800 w-28">{match.away_team}</span>
          </div>

          {!kickoffPassed ? (
            <div className="space-y-2">
              <p className="text-sm text-gray-500">
                До дедлайна: <Countdown kickoffAt={match.kickoff_at} />
              </p>
              <button
                onClick={() => mutation.mutate()}
                disabled={mutation.isPending || saved}
                className="btn-primary w-full"
              >
                {saved ? '✓ Сохранено' : mutation.isPending ? 'Сохранение...' : 'Сохранить прогноз'}
              </button>
            </div>
          ) : (
            <div className="p-3 bg-gray-50 rounded-lg">
              <p className="text-sm text-gray-500">Приём прогнозов завершён</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
