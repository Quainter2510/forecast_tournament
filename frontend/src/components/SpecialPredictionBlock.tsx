import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { specialApi } from '../api/endpoints'
import PlayerSearch from './PlayerSearch'

const WC2026_TEAMS = [
  'Германия', 'Франция', 'Испания', 'Португалия', 'Англия', 'Нидерланды',
  'Бельгия', 'Италия', 'Бразилия', 'Аргентина', 'Уругвай', 'Колумбия',
  'Эквадор', 'Чили', 'Перу', 'США', 'Мексика', 'Канада', 'Марокко',
  'Сенегал', 'Египет', 'Гана', 'Нигерия', 'Кот-д'Ивуар', 'Тунис',
  'Камерун', 'Япония', 'Южная Корея', 'Австралия', 'Иран', 'Саудовская Аравия',
  'Катар', 'Россия', 'Сербия', 'Хорватия', 'Польша', 'Дания', 'Швеция',
  'Швейцария', 'Австрия', 'Венгрия', 'Чехия', 'Словакия', 'Румыния',
  'Греция', 'Турция', 'Украина', 'Беларусь',
]

export default function SpecialPredictionBlock() {
  const qc = useQueryClient()
  const { data: sp, isLoading } = useQuery({ queryKey: ['special-my'], queryFn: specialApi.getMy })
  const { data: allSp } = useQuery({
    queryKey: ['special-all'],
    queryFn: specialApi.getAll,
    retry: false,
  })

  const [champion, setChampion] = useState('')
  const [scorer, setScorer] = useState<{ name: string; id: number } | null>(null)
  const [saved, setSaved] = useState(false)

  const mutation = useMutation({
    mutationFn: () =>
      specialApi.save({
        champion_team: champion || undefined,
        top_scorer_name: scorer?.name,
        top_scorer_api_id: scorer?.id,
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['special-my'] })
      setSaved(true)
      setTimeout(() => setSaved(false), 2000)
    },
  })

  if (isLoading) return null

  const isLocked = sp?.is_locked

  return (
    <div className="card">
      <h2 className="text-lg font-semibold text-gray-800 mb-4">🎯 Чемпион &amp; Бомбардир</h2>

      {!isLocked ? (
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-600 mb-1">Победитель турнира</label>
            <select
              className="input"
              value={champion || sp?.champion_team || ''}
              onChange={e => setChampion(e.target.value)}
            >
              <option value="">— выберите команду —</option>
              {WC2026_TEAMS.map(t => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-600 mb-1">Лучший бомбардир</label>
            <PlayerSearch
              defaultValue={sp?.top_scorer_name || ''}
              onSelect={p => setScorer(p)}
            />
          </div>
          <button
            onClick={() => mutation.mutate()}
            disabled={mutation.isPending}
            className="btn-primary"
          >
            {saved ? '✓ Сохранено' : mutation.isPending ? 'Сохранение...' : 'Сохранить прогноз'}
          </button>
        </div>
      ) : (
        <div className="space-y-3">
          {sp && (
            <div className="p-3 bg-blue-50 rounded-lg">
              <p className="text-sm text-gray-600">
                Мой прогноз: <span className="font-semibold">{sp.champion_team || '—'}</span>
                {' / '}<span className="font-semibold">{sp.top_scorer_name || '—'}</span>
              </p>
            </div>
          )}
          {allSp && (
            <div>
              <p className="text-xs text-gray-400 mb-2">Прогнозы всех участников:</p>
              <div className="space-y-1">
                {allSp.map((s: any) => (
                  <div key={s.user_id} className="flex justify-between text-sm">
                    <span className="text-gray-600 truncate">{s.champion_team || '—'} / {s.top_scorer_name || '—'}</span>
                    <span className="text-gray-400 shrink-0 ml-2">
                      {(s.champion_points ?? 0) + (s.scorer_points ?? 0)} очков
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
