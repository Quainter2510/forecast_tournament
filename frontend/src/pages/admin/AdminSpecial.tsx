import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { specialApi } from '../../api/endpoints'
import PlayerSearch from '../../components/PlayerSearch'

export default function AdminSpecial() {
  const qc = useQueryClient()
  const [scorer, setScorer] = useState<{ name: string; id: number } | null>(null)
  const [done, setDone] = useState<string | null>(null)

  const scorerMutation = useMutation({
    mutationFn: () => specialApi.setScorerResult(scorer!.id, scorer!.name),
    onSuccess: (data) => {
      setDone(`Начислено ${data.awarded_count} игрокам за бомбардира «${data.player_name}»`)
      qc.invalidateQueries({ queryKey: ['leaderboard'] })
    },
  })

  return (
    <div className="max-w-2xl mx-auto space-y-6 pb-20 md:pb-0">
      <h1 className="text-xl font-bold text-gray-900">🎯 Спецпрогнозы — начисление</h1>

      <div className="card space-y-4">
        <h2 className="font-semibold text-gray-700">Лучший бомбардир турнира</h2>
        <p className="text-sm text-gray-500">
          После завершения турнира введите имя бомбардира. Система начислит 10 очков всем, кто угадал.
        </p>
        <PlayerSearch
          onSelect={(p) => setScorer(p)}
        />
        {scorer && (
          <p className="text-sm text-blue-600">Выбран: {scorer.name}</p>
        )}
        <button
          onClick={() => scorerMutation.mutate()}
          disabled={!scorer || scorerMutation.isPending}
          className="btn-primary"
        >
          {scorerMutation.isPending ? 'Начисление...' : 'Начислить очки за бомбардира'}
        </button>
        {done && <p className="text-green-600 text-sm">{done}</p>}
      </div>

      <div className="card">
        <h2 className="font-semibold text-gray-700 mb-2">Победитель турнира</h2>
        <p className="text-sm text-gray-500">
          Очки за победителя начисляются автоматически при вводе результата финального матча.
        </p>
      </div>
    </div>
  )
}
