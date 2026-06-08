import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { matchesApi } from '../../api/endpoints'
import { formatDateTime } from '../../utils/dates'

export default function AdminMatches() {
  const qc = useQueryClient()
  const [syncing, setSyncing] = useState(false)
  const [resultMatch, setResultMatch] = useState<string | null>(null)
  const [homeScore, setHomeScore] = useState('')
  const [awayScore, setAwayScore] = useState('')

  const { data: days } = useQuery({ queryKey: ['match-days'], queryFn: matchesApi.getDays })

  const [selectedDate, setSelectedDate] = useState<string | null>(null)
  const { data: matches } = useQuery({
    queryKey: ['matches', selectedDate],
    queryFn: () => matchesApi.getByDate(selectedDate!),
    enabled: !!selectedDate,
  })

  const resultMutation = useMutation({
    mutationFn: ({ id, home, away }: { id: string; home: number; away: number }) =>
      matchesApi.setResult(id, home, away),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['matches', selectedDate] })
      setResultMatch(null)
    },
  })

  const handleSync = async () => {
    setSyncing(true)
    try { await matchesApi.sync() } finally { setSyncing(false) }
    qc.invalidateQueries({ queryKey: ['match-days'] })
    if (selectedDate) qc.invalidateQueries({ queryKey: ['matches', selectedDate] })
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6 pb-20 md:pb-0">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-bold text-gray-900">⚽ Управление матчами</h1>
        <button onClick={handleSync} disabled={syncing} className="btn-secondary text-sm">
          {syncing ? 'Синхронизация...' : '🔄 Синхронизировать с API'}
        </button>
      </div>

      {/* Date selector */}
      <div className="flex gap-2 flex-wrap">
        {(days ?? []).map((d: any) => (
          <button
            key={d.date}
            onClick={() => setSelectedDate(d.date)}
            className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
              selectedDate === d.date
                ? 'bg-blue-600 text-white'
                : 'bg-white border border-gray-200 text-gray-600 hover:border-blue-300'
            }`}
          >
            {d.date}
          </button>
        ))}
      </div>

      {/* Matches */}
      {selectedDate && (
        <div className="space-y-3">
          {(matches ?? []).map((m: any) => (
            <div key={m.id} className="card">
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-semibold">{m.home_team} vs {m.away_team}</p>
                  <p className="text-sm text-gray-400">{formatDateTime(m.kickoff_at)} · {m.stage}</p>
                  <p className="text-xs mt-1">
                    <span className={`px-2 py-0.5 rounded-full text-xs ${
                      m.status === 'finished' ? 'bg-green-100 text-green-700' :
                      m.status === 'live' ? 'bg-orange-100 text-orange-700' :
                      'bg-gray-100 text-gray-600'
                    }`}>
                      {m.status}
                    </span>
                    {m.home_score_ft !== null && (
                      <span className="ml-2 font-bold">{m.home_score_ft}:{m.away_score_ft}</span>
                    )}
                  </p>
                </div>
                <button
                  onClick={() => { setResultMatch(m.id); setHomeScore(''); setAwayScore('') }}
                  className="btn-secondary text-sm"
                >
                  Ввести результат
                </button>
              </div>

              {resultMatch === m.id && (
                <div className="mt-3 flex items-center gap-3 pt-3 border-t border-gray-100">
                  <input
                    type="number" min={0} max={20} placeholder="Хозяева"
                    className="input w-24" value={homeScore}
                    onChange={e => setHomeScore(e.target.value)}
                  />
                  <span className="text-gray-400">:</span>
                  <input
                    type="number" min={0} max={20} placeholder="Гости"
                    className="input w-24" value={awayScore}
                    onChange={e => setAwayScore(e.target.value)}
                  />
                  <button
                    onClick={() => resultMutation.mutate({
                      id: m.id,
                      home: parseInt(homeScore),
                      away: parseInt(awayScore),
                    })}
                    disabled={homeScore === '' || awayScore === '' || resultMutation.isPending}
                    className="btn-primary text-sm"
                  >
                    Сохранить
                  </button>
                  <button onClick={() => setResultMatch(null)} className="btn-secondary text-sm">
                    Отмена
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
