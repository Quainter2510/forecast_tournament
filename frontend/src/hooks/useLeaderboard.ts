import { useQuery } from '@tanstack/react-query'
import { leaderboardApi } from '../api/endpoints'

export function useLeaderboard() {
  return useQuery({
    queryKey: ['leaderboard'],
    queryFn: leaderboardApi.get,
    refetchInterval: 60_000,
  })
}

export function useMyStanding() {
  return useQuery({
    queryKey: ['leaderboard-me'],
    queryFn: leaderboardApi.me,
    refetchInterval: 60_000,
  })
}
