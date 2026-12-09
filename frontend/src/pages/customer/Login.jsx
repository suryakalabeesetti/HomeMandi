import { useState } from 'react'
import { Link, useNavigate, useLocation } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext.jsx'
import { apiErrorMessage } from '../../services/api'
import PasswordInput from '../../components/PasswordInput.jsx'

export default function Login() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [email, setEmail] = useState('customer@homemandi.demo')
  const [password, setPassword] = useState('Customer@123')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError(''); setLoading(true)
    try {
      await login('customer', email, password)
      navigate(location.state?.from || '/')
    } catch (e2) {
      setError(apiErrorMessage(e2))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <div className="card auth-card">
        <h2>Welcome Back</h2>
        <p className="auth-sub">Login to order your favourite mandi</p>
        <form onSubmit={handleSubmit}>
          <div className="form-group"><label>Email</label><input required type="email" className="form-control" value={email} onChange={(e) => setEmail(e.target.value)} /></div>
          <div className="form-group"><label>Password</label><PasswordInput required value={password} onChange={(e) => setPassword(e.target.value)} /></div>
          {error && <div className="alert alert-error">{error}</div>}
          <button className="btn btn-primary btn-block" disabled={loading}>{loading ? 'Logging in...' : 'Login'}</button>
        </form>
        <p className="auth-sub mt-16">
          New to Home Mandi? <Link to="/register" style={{ color: 'var(--orange-dark)', fontWeight: 600 }}>Create an account</Link>
        </p>
        <p className="auth-sub" style={{ fontSize: 12 }}>Demo login prefilled: customer@homemandi.demo / Customer@123</p>
        <p className="auth-sub" style={{ fontSize: 12.5, marginTop: 14 }}>
          Are you a restaurant partner or Home Mandi admin? This page is for customer accounts only -
          use <Link to="/restaurant/login" style={{ color: 'var(--orange-dark)', fontWeight: 600 }}>Restaurant Login</Link> or{' '}
          <Link to="/admin/login" style={{ color: 'var(--orange-dark)', fontWeight: 600 }}>Admin Login</Link> instead.
        </p>
      </div>
    </div>
  )
}
