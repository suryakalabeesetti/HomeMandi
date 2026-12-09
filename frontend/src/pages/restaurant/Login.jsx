import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext.jsx'
import { apiErrorMessage } from '../../services/api'
import PasswordInput from '../../components/PasswordInput.jsx'

export default function RestaurantLogin() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('owner.royalmandi@homemandi.demo')
  const [password, setPassword] = useState('Owner@123')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError(''); setLoading(true)
    try {
      await login('restaurant', email, password)
      navigate('/restaurant/dashboard')
    } catch (e2) {
      setError(apiErrorMessage(e2))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <div className="card auth-card">
        <h2>Restaurant Partner Login</h2>
        <p className="auth-sub">Manage your menu, orders and earnings</p>
        <form onSubmit={handleSubmit}>
          <div className="form-group"><label>Email</label><input required type="email" className="form-control" value={email} onChange={(e) => setEmail(e.target.value)} /></div>
          <div className="form-group"><label>Password</label><PasswordInput required value={password} onChange={(e) => setPassword(e.target.value)} /></div>
          {error && <div className="alert alert-error">{error}</div>}
          <button className="btn btn-primary btn-block" disabled={loading}>{loading ? 'Logging in...' : 'Login'}</button>
        </form>
        <p className="auth-sub mt-16">New restaurant? <Link to="/restaurant/register">Apply to become a partner</Link></p>
        <p className="auth-sub"><Link to="/">&larr; Back to Home Mandi</Link></p>
        <p className="auth-sub" style={{ fontSize: 12 }}>Demo login prefilled - all 7 owner passwords are Owner@123 (see README for emails)</p>
      </div>
    </div>
  )
}
