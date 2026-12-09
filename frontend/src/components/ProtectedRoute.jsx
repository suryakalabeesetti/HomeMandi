import { Navigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'

export default function ProtectedRoute({ role, children, loginPath = '/login' }) {
  const { user, loading } = useAuth()

  if (loading) return <div className="spinner-wrap">Loading...</div>
  if (!user || user.role !== role) return <Navigate to={loginPath} replace />
  return children
}
