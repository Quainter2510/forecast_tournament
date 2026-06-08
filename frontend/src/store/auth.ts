import { create } from 'zustand'
import { persist } from 'zustand/middleware'

export interface AuthUser {
  id: string
  nickname: string
  avatar_url: string | null
  system_role: 'superadmin' | 'user'
  tournament_role: 'admin' | 'player' | null
}

interface AuthState {
  user: AuthUser | null
  accessToken: string | null
  isLoggedIn: boolean
  isNewUser: boolean
  setAuth: (user: AuthUser, token: string, isNew?: boolean) => void
  setAccessToken: (token: string) => void
  setUser: (user: AuthUser) => void
  setNewUser: (v: boolean) => void
  logout: () => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      accessToken: null,
      isLoggedIn: false,
      isNewUser: false,
      setAuth: (user, token, isNew = false) =>
        set({ user, accessToken: token, isLoggedIn: true, isNewUser: isNew }),
      setAccessToken: (token) => set({ accessToken: token }),
      setUser: (user) => set({ user }),
      setNewUser: (v) => set({ isNewUser: v }),
      logout: () => set({ user: null, accessToken: null, isLoggedIn: false, isNewUser: false }),
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({ accessToken: state.accessToken, user: state.user, isLoggedIn: state.isLoggedIn }),
    }
  )
)

export const isAdmin = (user: AuthUser | null) =>
  user?.system_role === 'superadmin' || user?.tournament_role === 'admin'
