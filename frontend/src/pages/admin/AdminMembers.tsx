import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { adminApi } from '../../api/endpoints'
import { useAuthStore } from '../../store/auth'

export default function AdminMembers() {
  const qc = useQueryClient()
  const { user } = useAuthStore()
  const { data: members, isLoading } = useQuery({
    queryKey: ['admin-members'],
    queryFn: adminApi.getMembers,
  })

  const roleMutation = useMutation({
    mutationFn: ({ userId, role }: { userId: string; role: string }) =>
      adminApi.updateRole(userId, role),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['admin-members'] }),
  })

  const removeMutation = useMutation({
    mutationFn: (userId: string) => adminApi.removeMember(userId),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['admin-members'] }),
  })

  return (
    <div className="max-w-3xl mx-auto space-y-4 pb-20 md:pb-0">
      <h1 className="text-xl font-bold text-gray-900">👥 Участники</h1>

      {isLoading ? (
        <div className="text-center py-12 text-gray-400">Загрузка...</div>
      ) : (
        <div className="card p-0 overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-xs text-gray-400 bg-gray-50 border-b border-gray-100">
                <th className="px-4 py-3">Игрок</th>
                <th className="px-4 py-3">Роль</th>
                <th className="px-4 py-3 text-right">Очки</th>
                <th className="px-4 py-3"></th>
              </tr>
            </thead>
            <tbody>
              {(members ?? []).map((m: any) => {
                const isMe = m.user_id === user?.id
                return (
                  <tr key={m.user_id} className={`border-b border-gray-50 ${isMe ? 'bg-blue-50' : ''}`}>
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2">
                        {m.avatar_url ? (
                          <img src={m.avatar_url} className="w-6 h-6 rounded-full" alt="" />
                        ) : (
                          <div className="w-6 h-6 rounded-full bg-gray-100 flex items-center justify-center text-xs">
                            {m.nickname[0]}
                          </div>
                        )}
                        <span className={isMe ? 'font-semibold text-blue-700' : ''}>{m.nickname}</span>
                      </div>
                    </td>
                    <td className="px-4 py-3">
                      <span className={`px-2 py-0.5 rounded-full text-xs ${
                        m.tournament_role === 'admin' ? 'bg-purple-100 text-purple-700' : 'bg-gray-100 text-gray-600'
                      }`}>
                        {m.tournament_role === 'admin' ? '🔧 Админ' : '🎮 Игрок'}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-right font-bold">{m.total_points}</td>
                    <td className="px-4 py-3 text-right">
                      {!isMe && (
                        <div className="flex gap-2 justify-end">
                          <button
                            onClick={() => roleMutation.mutate({
                              userId: m.user_id,
                              role: m.tournament_role === 'admin' ? 'player' : 'admin',
                            })}
                            className="text-xs text-blue-600 hover:underline"
                          >
                            {m.tournament_role === 'admin' ? '→ Игрок' : '→ Админ'}
                          </button>
                          <button
                            onClick={() => confirm('Удалить участника?') && removeMutation.mutate(m.user_id)}
                            className="text-xs text-red-500 hover:underline"
                          >
                            Удалить
                          </button>
                        </div>
                      )}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
