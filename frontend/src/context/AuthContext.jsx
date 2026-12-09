import { createContext, useContext, useEffect, useState, useCallback } from 'react'
import api from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('hm_token')
    const storedUser = localStorage.getItem('hm_user')
    if (token && storedUser) {
      setUser(JSON.parse(storedUser))
    }
    setLoading(false)
  }, [])

  const login = useCallback(async (portal, email, password) => {
    const endpoint = portal === 'customer' ? '/api/auth/login' : portal === 'restaurant' ? '/api/auth/restaurant/login' : '/api/auth/admin/login'
    const { data } = await api.post(endpoint, { email, password })
    localStorage.setItem('hm_token', data.access_token)
    localStorage.setItem('hm_user', JSON.stringify(data.user))
    setUser(data.user)
    return data.user
  }, [])

  const register = useCallback(async (full_name, email, phone, password) => {
    const { data } = await api.post('/api/auth/register', { full_name, email, phone, password })
    localStorage.setItem('hm_token', data.access_token)
    localStorage.setItem('hm_user', JSON.stringify(data.user))
    setUser(data.user)
    return data.user
  }, [])

  const registerRestaurant = useCallback(async (payload) => {
    const { data } = await api.post('/api/restaurant-applications', payload)
    localStorage.setItem('hm_token', data.access_token)
    localStorage.setItem('hm_user', JSON.stringify(data.user))
    setUser(data.user)
    return data.user
  }, [])

  const logout = useCallback(() => {
    localStorage.removeItem('hm_token')
    localStorage.removeItem('hm_user')
    setUser(null)
  }, [])

  return (
    <AuthContext.Provider value={{ user, loading, login, register, registerRestaurant, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
