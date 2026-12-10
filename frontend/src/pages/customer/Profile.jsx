import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api, { apiErrorMessage } from '../../services/api'
import { useAuth } from '../../context/AuthContext.jsx'

export default function Profile() {
  const { user } = useAuth()
  const [form, setForm] = useState({ full_name: user?.full_name || '', phone: user?.phone || '' })
  const { data: loyalty } = useQuery({
    queryKey: ['loyalty'],
    queryFn: async ({ signal }) => (await api.get('/api/loyalty/mine', { signal })).data,
  })
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  const handleSave = async (e) => {
    e.preventDefault()
    setMessage(''); setError('')
    try {
      const { data } = await api.put('/api/auth/me', form)
      localStorage.setItem('hm_user', JSON.stringify(data))
      setMessage('Profile updated successfully.')
    } catch (e2) {
      setError(apiErrorMessage(e2))
    }
  }

  return (
    <div className="container section" style={{ maxWidth: 560 }}>
      <h2>My Profile</h2>
      <div className="card mb-16">
        <form onSubmit={handleSave}>
          <div className="form-group"><label>Full Name</label><input className="form-control" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} /></div>
          <div className="form-group"><label>Phone</label><input className="form-control" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} /></div>
          <div className="form-group"><label>Email</label><input className="form-control" value={user?.email} disabled /></div>
          {message && <div className="alert alert-success">{message}</div>}
          {error && <div className="alert alert-error">{error}</div>}
          <button className="btn btn-primary">Save Changes</button>
        </form>
      </div>

      {loyalty && (
        <div className="card mb-16">
          <h4>Loyalty Points</h4>
          <div className="flex-between"><span>Balance</span><strong>{loyalty.points_balance} pts</strong></div>
        </div>
      )}

      <div className="card" style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
        <Link className="btn btn-outline" to="/addresses">Manage Addresses</Link>
        <Link className="btn btn-outline" to="/returns">Steel Thali Returns</Link>
        <Link className="btn btn-outline" to="/orders">Order History</Link>
      </div>
    </div>
  )
}
