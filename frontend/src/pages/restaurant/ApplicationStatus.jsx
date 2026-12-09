import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api, { apiErrorMessage } from '../../services/api'
import { useAuth } from '../../context/AuthContext.jsx'

const STATUS_COPY = {
  pending: { title: 'Application under review', body: 'Our team is reviewing your restaurant application. This usually takes 1-2 business days.' },
  needs_info: { title: 'More information needed', body: 'Please review the note below and resubmit your application.' },
  rejected: { title: 'Application rejected', body: 'Your application was not approved this time. See the reason below - you can update your details and resubmit.' },
}

export default function RestaurantApplicationStatus() {
  const navigate = useNavigate()
  const { logout } = useAuth()
  const [restaurant, setRestaurant] = useState(null)
  const [form, setForm] = useState(null)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  const load = () => api.get('/api/restaurant-applications/status').then((res) => {
    setRestaurant(res.data)
    if (res.data.status !== 'approved') setForm(res.data)
  })
  useEffect(() => { load() }, [])

  if (!restaurant) return <div className="spinner-wrap">Loading...</div>

  if (restaurant.status === 'approved' && !restaurant.onboarding_completed) {
    return <OnboardingChecklist restaurant={restaurant} onDone={() => navigate('/restaurant/dashboard')} />
  }

  if (restaurant.status === 'approved') {
    navigate('/restaurant/dashboard')
    return null
  }

  const copy = STATUS_COPY[restaurant.status] || STATUS_COPY.pending

  const handleResubmit = async (e) => {
    e.preventDefault()
    setMessage(''); setError('')
    try {
      const { data } = await api.put('/api/restaurant-applications/resubmit', {
        name: form.name, description: form.description, address: form.address, city: form.city,
        postal_code: form.postal_code, cuisine: form.cuisine, cover_image: form.cover_image,
        logo_image: form.logo_image, prep_capacity_per_hour: form.prep_capacity_per_hour,
        opening_time: form.opening_time, closing_time: form.closing_time,
        fssai_number: form.fssai_number, business_registration_number: form.business_registration_number,
        id_proof_document: form.id_proof_document, bank_account_holder: form.bank_account_holder,
        bank_account_number: form.bank_account_number, bank_ifsc: form.bank_ifsc,
      })
      setRestaurant(data)
      setMessage('Application resubmitted - now pending review again.')
    } catch (e2) {
      setError(apiErrorMessage(e2))
    }
  }

  return (
    <div className="container" style={{ paddingTop: 40, paddingBottom: 40 }}>
      <div className="card" style={{ maxWidth: 640, margin: '0 auto' }}>
        <div className="flex-between">
          <h2>{copy.title}</h2>
          <button className="btn btn-ghost btn-sm" onClick={() => { logout(); navigate('/restaurant/login') }}>Logout</button>
        </div>
        <p>{copy.body}</p>
        {restaurant.rejection_reason && <div className="alert alert-error">{restaurant.rejection_reason}</div>}

        {(restaurant.status === 'rejected' || restaurant.status === 'needs_info') && form && (
          <form onSubmit={handleResubmit} className="mt-16">
            <h4>Update your details</h4>
            <div className="form-row">
              <div className="form-group"><label>Restaurant Name</label><input className="form-control" value={form.name || ''} onChange={(e) => setForm({ ...form, name: e.target.value })} /></div>
              <div className="form-group"><label>Cuisine</label><input className="form-control" value={form.cuisine || ''} onChange={(e) => setForm({ ...form, cuisine: e.target.value })} /></div>
            </div>
            <div className="form-row">
              <div className="form-group"><label>FSSAI Number</label><input className="form-control" value={form.fssai_number || ''} onChange={(e) => setForm({ ...form, fssai_number: e.target.value })} /></div>
              <div className="form-group"><label>Business Registration Number</label><input className="form-control" value={form.business_registration_number || ''} onChange={(e) => setForm({ ...form, business_registration_number: e.target.value })} /></div>
            </div>
            <div className="form-row">
              <div className="form-group"><label>Bank Account Holder</label><input className="form-control" value={form.bank_account_holder || ''} onChange={(e) => setForm({ ...form, bank_account_holder: e.target.value })} /></div>
              <div className="form-group"><label>Bank Account Number</label><input className="form-control" value={form.bank_account_number || ''} onChange={(e) => setForm({ ...form, bank_account_number: e.target.value })} /></div>
            </div>
            <div className="form-group"><label>IFSC Code</label><input className="form-control" value={form.bank_ifsc || ''} onChange={(e) => setForm({ ...form, bank_ifsc: e.target.value })} /></div>
            {message && <div className="alert alert-success">{message}</div>}
            {error && <div className="alert alert-error">{error}</div>}
            <button className="btn btn-primary mt-16">Resubmit Application</button>
          </form>
        )}
      </div>
    </div>
  )
}

function OnboardingChecklist({ restaurant, onDone }) {
  const [state, setState] = useState(restaurant)
  const [error, setError] = useState('')

  const ack = async (path) => {
    const { data } = await api.post(`/api/restaurant-dashboard/onboarding/${path}`)
    setState(data)
  }

  const complete = async () => {
    setError('')
    try {
      const { data } = await api.post('/api/restaurant-dashboard/onboarding/complete')
      setState(data)
      onDone()
    } catch (e2) {
      setError(apiErrorMessage(e2))
    }
  }

  return (
    <div className="container" style={{ paddingTop: 40, paddingBottom: 40 }}>
      <div className="card" style={{ maxWidth: 560, margin: '0 auto' }}>
        <h2>You're approved! 🎉</h2>
        <p>Finish onboarding to start accepting orders on Home Mandi.</p>

        <div className="form-group mt-16">
          <label style={{ display: 'flex', gap: 10, alignItems: 'flex-start' }}>
            <input type="checkbox" checked={state.commission_acknowledged} onChange={() => !state.commission_acknowledged && ack('acknowledge-commission')} />
            <span>I understand Home Mandi charges a platform commission on each delivered order's food subtotal (not on delivery fees or steel thali deposits).</span>
          </label>
        </div>
        <div className="form-group">
          <label style={{ display: 'flex', gap: 10, alignItems: 'flex-start' }}>
            <input type="checkbox" checked={state.thali_policy_acknowledged} onChange={() => !state.thali_policy_acknowledged && ack('acknowledge-thali-policy')} />
            <span>I understand the steel thali deposit policy: deposits are refundable to customers and I must verify returned containers before any refund is approved.</span>
          </label>
        </div>

        {error && <div className="alert alert-error">{error}</div>}
        <button className="btn btn-primary btn-block mt-16" disabled={!state.commission_acknowledged || !state.thali_policy_acknowledged} onClick={complete}>
          Complete Onboarding &amp; Go to Dashboard
        </button>
      </div>
    </div>
  )
}
