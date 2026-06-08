import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './store/auth'
import Layout from './components/Layout'
import Login from './pages/Login'
import SetupProfile from './pages/SetupProfile'
import TournamentJoin from './pages/TournamentJoin'
import Tournament from './pages/Tournament'
import Tour from './pages/Tour'
import PredictMatch from './pages/PredictMatch'
import MatchPredictions from './pages/MatchPredictions'
import Profile from './pages/Profile'
import AdminMatches from './pages/admin/AdminMatches'
import AdminMembers from './pages/admin/AdminMembers'
import AdminSpecial from './pages/admin/AdminSpecial'
import AdminSettings from './pages/admin/AdminSettings'

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isLoggedIn, user } = useAuthStore()
  if (!isLoggedIn) return <Navigate to="/login" replace />
  if (isLoggedIn && user && !user.tournament_role && user.system_role !== 'superadmin') {
    return <Navigate to="/join" replace />
  }
  return <>{children}</>
}

export default function App() {
  const { isLoggedIn, isNewUser } = useAuthStore()

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/setup-profile" element={<SetupProfile />} />
        <Route path="/join" element={<TournamentJoin />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Layout />
            </ProtectedRoute>
          }
        >
          <Route index element={<Tournament />} />
          <Route path="tour/:date" element={<Tour />} />
          <Route path="match/:id/predict" element={<PredictMatch />} />
          <Route path="match/:id/predictions" element={<MatchPredictions />} />
          <Route path="profile" element={<Profile />} />
          <Route path="admin/matches" element={<AdminMatches />} />
          <Route path="admin/members" element={<AdminMembers />} />
          <Route path="admin/special" element={<AdminSpecial />} />
          <Route path="admin/settings" element={<AdminSettings />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
