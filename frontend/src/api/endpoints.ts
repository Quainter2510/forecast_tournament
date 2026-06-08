import api from './client'

// ── Auth ────────────────────────────────────────────────────────────────────

export const authApi = {
  me: () => api.get('/auth/me').then(r => r.data),
  updateNickname: (nickname: string) => api.patch('/auth/me', { nickname }).then(r => r.data),
  joinTournament: (password: string) => api.post('/auth/tournament-join', { password }).then(r => r.data),
  logout: () => api.post('/auth/logout').then(r => r.data),
  telegramVerify: (data: object) => api.post('/auth/telegram/verify', data).then(r => r.data),
}

// ── Matches ─────────────────────────────────────────────────────────────────

export const matchesApi = {
  getDays: () => api.get('/matches/days').then(r => r.data),
  getByDate: (date: string) => api.get('/matches', { params: { date } }).then(r => r.data),
  getById: (id: string) => api.get(`/matches/${id}`).then(r => r.data),
  getPredictions: (id: string) => api.get(`/matches/${id}/predictions`).then(r => r.data),
  // Admin
  create: (data: object) => api.post('/matches', data).then(r => r.data),
  update: (id: string, data: object) => api.patch(`/matches/${id}`, data).then(r => r.data),
  setResult: (id: string, home: number, away: number) =>
    api.post(`/matches/${id}/result`, { home_score_ft: home, away_score_ft: away }).then(r => r.data),
  sync: () => api.post('/admin/sync').then(r => r.data),
  recalculate: () => api.post('/admin/recalculate').then(r => r.data),
}

// ── Predictions ──────────────────────────────────────────────────────────────

export const predictionsApi = {
  saveBatch: (predictions: { match_id: string; home: number; away: number }[]) =>
    api.post('/predictions/batch', { predictions }).then(r => r.data),
  myPredictions: () => api.get('/predictions/my').then(r => r.data),
  tourPoints: (date: string) => api.get(`/predictions/tour/${date}`).then(r => r.data),
}

// ── Special predictions ───────────────────────────────────────────────────

export const specialApi = {
  getMy: () => api.get('/special-prediction/my').then(r => r.data),
  getAll: () => api.get('/special-prediction/all').then(r => r.data),
  save: (data: { champion_team?: string; top_scorer_name?: string; top_scorer_api_id?: number }) =>
    api.put('/special-prediction', data).then(r => r.data),
  searchPlayers: (q: string) => api.get('/players/search', { params: { q } }).then(r => r.data),
  setScorerResult: (player_api_id: number, player_name: string) =>
    api.post('/admin/scorer-result', { player_api_id, player_name }).then(r => r.data),
}

// ── Leaderboard ──────────────────────────────────────────────────────────

export const leaderboardApi = {
  get: () => api.get('/leaderboard').then(r => r.data),
  me: () => api.get('/leaderboard/me').then(r => r.data),
}

// ── Admin ────────────────────────────────────────────────────────────────

export const adminApi = {
  getMembers: () => api.get('/admin/members').then(r => r.data),
  updateRole: (userId: string, role: string) =>
    api.patch(`/admin/members/${userId}/role`, { role }).then(r => r.data),
  removeMember: (userId: string) => api.delete(`/admin/members/${userId}`).then(r => r.data),
  changePassword: (newPassword: string) =>
    api.patch('/admin/tournament/password', { new_password: newPassword }).then(r => r.data),
}
