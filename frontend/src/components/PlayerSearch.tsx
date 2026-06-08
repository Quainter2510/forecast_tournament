import { useState, useEffect, useRef } from 'react'
import { specialApi } from '../api/endpoints'

interface Player { id: number; name: string; team: string | null; photo: string | null }

interface Props {
  defaultValue?: string
  onSelect: (p: Player) => void
}

export default function PlayerSearch({ defaultValue = '', onSelect }: Props) {
  const [query, setQuery] = useState(defaultValue)
  const [results, setResults] = useState<Player[]>([])
  const [open, setOpen] = useState(false)
  const timer = useRef<ReturnType<typeof setTimeout>>()

  useEffect(() => {
    clearTimeout(timer.current)
    if (query.length < 2) { setResults([]); return }
    timer.current = setTimeout(async () => {
      const data = await specialApi.searchPlayers(query)
      setResults(data)
      setOpen(true)
    }, 400)
  }, [query])

  return (
    <div className="relative">
      <input
        type="text"
        className="input"
        placeholder="Поиск игрока..."
        value={query}
        onChange={e => setQuery(e.target.value)}
        onFocus={() => results.length && setOpen(true)}
        onBlur={() => setTimeout(() => setOpen(false), 200)}
      />
      {open && results.length > 0 && (
        <ul className="absolute z-10 w-full mt-1 bg-white border border-gray-200 rounded-lg shadow-lg max-h-48 overflow-y-auto">
          {results.map((p) => (
            <li
              key={p.id}
              className="flex items-center gap-2 px-3 py-2 hover:bg-gray-50 cursor-pointer text-sm"
              onMouseDown={() => { onSelect(p); setQuery(p.name); setOpen(false) }}
            >
              {p.photo && <img src={p.photo} className="w-6 h-6 rounded-full" alt="" />}
              <span className="font-medium">{p.name}</span>
              {p.team && <span className="text-gray-400">— {p.team}</span>}
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
