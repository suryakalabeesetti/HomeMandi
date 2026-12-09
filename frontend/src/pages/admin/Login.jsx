import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext.jsx'
import { apiErrorMessage } from '../../services/api'
import PasswordInput from '../../components/PasswordInput.jsx'

export default function AdminLogin() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('admin@homemandi.demo')
  const [password, setPassword] = useState('Admin@123')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError(''); setLoading(true)
    try {
      await login('admin', email, password)
      navigate('/admin/dashboard')
    } catch (e2) {
      setError(apiErrorMessage(e2))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <div className="card auth-card">
        <h2>Home Mandi Admin</h2>
        <p className="auth-sub">Platform administration</p>
        <form onSubmit={handleSubmit}>
          <div className="form-group"><label>Email</label><input required type="email" className="form-control" value={email} onChange={(e) => setEmail(e.target.value)} /></div>
          <div className="form-group"><label>Password</label><PasswordInput required value={password} onChange={(e) => setPassword(e.target.value)} /></div>
          {error && <div className="alert alert-error">{error}</div>}
          <button className="btn btn-primary btn-block" disabled={loading}>{loading ? 'Logging in...' : 'Login'}</button>
        </form>
        <p className="auth-sub mt-16"><Link to="/">&larr; Back to Home Mandi</Link></p>
      </div>
    </div>
  )
}
