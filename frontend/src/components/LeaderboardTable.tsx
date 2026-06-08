interface Entry {
  place: number
  user_id: string
  nickname: string
  avatar_url: string | null
  total_points: number
  exact_scores_count: number
  is_me: boolean
}

export default function LeaderboardTable({ entries }: { entries: Entry[] }) {
  if (!entries.length) {
    return <p className="text-gray-400 text-sm text-center py-4">Нет участников</p>
  }
  return (
    <table className="w-full text-sm">
      <thead>
        <tr className="text-left text-xs text-gray-400 border-b border-gray-100">
          <th className="pb-2 w-8">#</th>
          <th className="pb-2">Игрок</th>
          <th className="pb-2 text-right">Очки</th>
          <th className="pb-2 text-right">Точных</th>
        </tr>
      </thead>
      <tbody>
        {entries.map((e) => (
          <tr
            key={e.user_id}
            className={`border-b border-gray-50 ${e.is_me ? 'bg-blue-50 font-semibold' : ''}`}
          >
            <td className="py-2 text-gray-400">{e.place}</td>
            <td className="py-2">
              <div className="flex items-center gap-2">
                {e.avatar_url ? (
                  <img src={e.avatar_url} className="w-6 h-6 rounded-full" alt="" />
                ) : (
                  <div className="w-6 h-6 rounded-full bg-gray-100 flex items-center justify-center text-xs text-gray-500">
                    {e.nickname[0]?.toUpperCase()}
                  </div>
                )}
                <span className={e.is_me ? 'text-blue-700' : 'text-gray-800'}>{e.nickname}</span>
              </div>
            </td>
            <td className="py-2 text-right font-bold text-gray-800">{e.total_points}</td>
            <td className="py-2 text-right text-gray-500">{e.exact_scores_count}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
