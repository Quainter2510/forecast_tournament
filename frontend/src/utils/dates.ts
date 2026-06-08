export function formatDate(dateStr: string): string {
  return new Date(dateStr).toLocaleDateString('ru-RU', {
    day: 'numeric', month: 'long',
  })
}

export function formatDateTime(dateStr: string): string {
  return new Date(dateStr).toLocaleString('ru-RU', {
    day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit',
  })
}

export function formatTime(dateStr: string): string {
  return new Date(dateStr).toLocaleTimeString('ru-RU', {
    hour: '2-digit', minute: '2-digit',
  })
}

export function isKickoffPassed(kickoffAt: string): boolean {
  return new Date(kickoffAt) <= new Date()
}

export function getCountdown(kickoffAt: string): string {
  const diff = new Date(kickoffAt).getTime() - Date.now()
  if (diff <= 0) return 'Началось'
  const h = Math.floor(diff / 3_600_000)
  const m = Math.floor((diff % 3_600_000) / 60_000)
  const s = Math.floor((diff % 60_000) / 1_000)
  if (h > 24) {
    const d = Math.floor(h / 24)
    return `${d}д ${h % 24}ч`
  }
  return h > 0 ? `${h}ч ${m}м` : `${m}м ${s}с`
}
