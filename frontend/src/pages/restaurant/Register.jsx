import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext.jsx'
import { apiErrorMessage } from '../../services/api'
import PasswordInput from '../../components/PasswordInput.jsx'

const BLANK = {
  owner_full_name: '', owner_phone: '', owner_email: '', owner_password: '',
  business_contact_phone: '', name: '', description: '', address: '', city: '', postal_code: '',
  cuisine: '', opening_time: '10:00', closing_time: '23:00',
  fssai_number: '', business_registration_number: '',
  bank_account_holder: '', bank_account_number: '', bank_ifsc: '',
}

export default function RestaurantRegister() {
  const { registerRestaurant } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState(BLANK)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError(''); setLoading(true)
    try {
      await registerRestaurant(form)
      navigate('/restaurant/application-status')
    } catch (e2) {
      setError(apiErrorMessage(e2))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container" style={{ paddingTop: 40, paddingBottom: 40 }}>
      <div className="card" style={{ maxWidth: 640, margin: '0 auto' }}>
        <h2>Become a Home Mandi Partner</h2>
        <p className="auth-sub">Register your restaurant. An admin reviews every application before it goes live - this is not automatic.</p>
        <form onSubmit={handleSubmit}>
          <h4>Owner Details</h4>
          <div className="form-row">
            <div className="form-group"><label>Your Full Name</label><input required className="form-control" value={form.owner_full_name} onChange={set('owner_full_name')} /></div>
            <div className="form-group"><label>Phone</label><input required className="form-control" value={form.owner_phone} onChange={set('owner_phone')} /></div>
          </div>
          <div className="form-group"><label>Email</label><input required type="email" className="form-control" value={form.owner_email} onChange={set('owner_email')} /></div>
          <div className="form-group"><label>Password</label><PasswordInput required value={form.owner_password} onChange={set('owner_password')} /></div>

          <h4 className="mt-16">Restaurant Details</h4>
          <div className="form-row">
            <div className="form-group"><label>Restaurant Name</label><input required className="form-control" value={form.name} onChange={set('name')} /></div>
            <div className="form-group"><label>Cuisine</label><input required className="form-control" value={form.cuisine} onChange={set('cuisine')} /></div>
          </div>
          <div className="form-group"><label>Description</label><textarea className="form-control" rows={2} value={form.description} onChange={set('description')} /></div>
          <div className="form-row">
            <div className="form-group"><label>Address</label><input required className="form-control" value={form.address} onChange={set('address')} /></div>
            <div className="form-group"><label>City</label><input required className="form-control" value={form.city} onChange={set('city')} /></div>
          </div>
          <div className="form-row">
            <div className="form-group"><label>Postal Code</label><input className="form-control" value={form.postal_code} onChange={set('postal_code')} /></div>
            <div className="form-group"><label>Business Contact Phone</label><input className="form-control" value={form.business_contact_phone} onChange={set('business_contact_phone')} /></div>
          </div>

          <h4 className="mt-16">Verification (for admin review only - never shown publicly)</h4>
          <div className="form-row">
            <div className="form-group"><label>FSSAI Number</label><input className="form-control" value={form.fssai_number} onChange={set('fssai_number')} /></div>
            <div className="form-group"><label>Business Registration Number</label><input className="form-control" value={form.business_registration_number} onChange={set('business_registration_number')} /></div>
          </div>
          <div className="form-row">
            <div className="form-group"><label>Bank Account Holder</label><input className="form-control" value={form.bank_account_holder} onChange={set('bank_account_holder')} /></div>
            <div className="form-group"><label>Bank Account Number</label><input className="form-control" value={form.bank_account_number} onChange={set('bank_account_number')} /></div>
          </div>
          <div className="form-group"><label>IFSC Code</label><input className="form-control" value={form.bank_ifsc} onChange={set('bank_ifsc')} /></div>

          {error && <div className="alert alert-error">{error}</div>}
          <button className="btn btn-primary btn-block mt-16" disabled={loading}>{loading ? 'Submitting...' : 'Submit Application'}</button>
        </form>
        <p className="auth-sub mt-16">Already a partner? <Link to="/restaurant/login">Log in</Link></p>
      </div>
    </div>
  )
}
