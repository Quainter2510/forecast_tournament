import { useState, useEffect } from 'react'
import { getCountdown } from '../utils/dates'

export default function Countdown({ kickoffAt }: { kickoffAt: string }) {
  const [label, setLabel] = useState(() => getCountdown(kickoffAt))

  useEffect(() => {
    const id = setInterval(() => setLabel(getCountdown(kickoffAt)), 1000)
    return () => clearInterval(id)
  }, [kickoffAt])

  return <span className="text-xs text-orange-500 font-medium">{label}</span>
}
