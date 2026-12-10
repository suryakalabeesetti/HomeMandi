import { useEffect, useState } from 'react'
import api, { apiErrorMessage } from '../../services/api'
import { invalidateRestaurant } from '../../lib/queryClient.js'

const DAYS = [
  { key: 'mon', label: 'Mon' }, { key: 'tue', label: 'Tue' }, { key: 'wed', label: 'Wed' },
  { key: 'thu', label: 'Thu' }, { key: 'fri', label: 'Fri' }, { key: 'sat', label: 'Sat' }, { key: 'sun', label: 'Sun' },
]

export default function RestaurantProfile() {
  const [form, setForm] = useState(null)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  useEffect(() => { api.get('/api/restaurant-dashboard/profile').then((res) => setForm(res.data)) }, [])

  const toggleDay = (key) => {
    const days = new Set((form.weekly_working_days || '').split(',').filter(Boolean))
    if (days.has(key)) days.delete(key); else days.add(key)
    setForm({ ...form, weekly_working_days: Array.from(days).join(',') })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setMessage(''); setError('')
    try {
      const { data } = await api.put('/api/restaurant-dashboard/profile', {
        description: form.description,
        address: form.address,
        city: form.city,
        postal_code: form.postal_code,
        business_contact_phone: form.business_contact_phone,
        opening_time: form.opening_time,
        closing_time: form.closing_time,
        is_open: form.is_open,
        accepting_orders: form.accepting_orders,
        delivery_available: form.delivery_available,
        min_order_amount: Number(form.min_order_amount),
        cover_image: form.cover_image,
        logo_image: form.logo_image,
        prep_capacity_per_hour: form.prep_capacity_per_hour ? Number(form.prep_capacity_per_hour) : null,
        weekly_working_days: form.weekly_working_days,
        holiday_closed_until: form.holiday_closed_until || null,
        bank_account_holder: form.bank_account_holder,
        bank_account_number: form.bank_account_number,
        bank_ifsc: form.bank_ifsc,
      })
      setForm(data)
      setMessage('Profile updated successfully.')
      invalidateRestaurant(data.id)
    } catch (e2) {
      setError(apiErrorMessage(e2))
    }
  }

  if (!form) return <div className="spinner-wrap">Loading...</div>

  return (
    <div>
      <div className="dash-header"><h2>Restaurant Profile</h2></div>

      {form.status !== 'approved' && (
        <div className="alert alert-info mb-16">Your application status is <strong>{form.status}</strong>. Some settings only take effect once you're approved.</div>
      )}

      <form className="card mb-16" onSubmit={handleSubmit} style={{ maxWidth: 680 }}>
        <h4>Business Details</h4>
        <div className="form-group"><label>Restaurant Name</label><input className="form-control" value={form.name} disabled /></div>
        <div className="form-group"><label>Description</label><textarea className="form-control" rows={3} value={form.description || ''} onChange={(e) => setForm({ ...form, description: e.target.value })} /></div>
        <div className="form-row">
          <div className="form-group"><label>Cover Image URL</label><input className="form-control" value={form.cover_image || ''} onChange={(e) => setForm({ ...form, cover_image: e.target.value })} /></div>
          <div className="form-group"><label>Logo Image URL</label><input className="form-control" value={form.logo_image || ''} onChange={(e) => setForm({ ...form, logo_image: e.target.value })} /></div>
        </div>
        <div className="form-group"><label>Address</label><input className="form-control" value={form.address} onChange={(e) => setForm({ ...form, address: e.target.value })} /></div>
        <div className="form-row">
          <div className="form-group"><label>City</label><input className="form-control" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} /></div>
          <div className="form-group"><label>Postal Code</label><input className="form-control" value={form.postal_code || ''} onChange={(e) => setForm({ ...form, postal_code: e.target.value })} /></div>
        </div>
        <div className="form-group"><label>Business Contact Phone</label><input className="form-control" value={form.business_contact_phone || ''} onChange={(e) => setForm({ ...form, business_contact_phone: e.target.value })} /></div>

        <h4 className="mt-16">Operating Hours &amp; Capacity</h4>
        <div className="form-row">
          <div className="form-group"><label>Opening Time</label><input className="form-control" value={form.opening_time} onChange={(e) => setForm({ ...form, opening_time: e.target.value })} /></div>
          <div className="form-group"><label>Closing Time</label><input className="form-control" value={form.closing_time} onChange={(e) => setForm({ ...form, closing_time: e.target.value })} /></div>
        </div>
        <div className="form-group">
          <label>Working Days</label>
          <div className="tag-row">
            {DAYS.map((d) => (
              <button type="button" key={d.key} className={`chip ${(form.weekly_working_days || '').includes(d.key) ? 'active' : ''}`} onClick={() => toggleDay(d.key)}>
                {d.label}
              </button>
            ))}
          </div>
        </div>
        <div className="form-row">
          <div className="form-group"><label>Minimum Order Amount (Rs.)</label><input type="number" className="form-control" value={form.min_order_amount} onChange={(e) => setForm({ ...form, min_order_amount: e.target.value })} /></div>
          <div className="form-group"><label>Prep Capacity (orders/hour)</label><input type="number" className="form-control" value={form.prep_capacity_per_hour || ''} onChange={(e) => setForm({ ...form, prep_capacity_per_hour: e.target.value })} /></div>
        </div>
        <div className="form-group"><label>Holiday closed until (optional)</label><input type="date" className="form-control" value={form.holiday_closed_until || ''} onChange={(e) => setForm({ ...form, holiday_closed_until: e.target.value })} /></div>
        <div className="form-row">
          <label style={{ display: 'flex', gap: 8 }}><input type="checkbox" checked={form.is_open} onChange={(e) => setForm({ ...form, is_open: e.target.checked })} /> Currently Open</label>
          <label style={{ display: 'flex', gap: 8 }}><input type="checkbox" checked={form.accepting_orders} onChange={(e) => setForm({ ...form, accepting_orders: e.target.checked })} /> Accepting New Orders</label>
          <label style={{ display: 'flex', gap: 8 }}><input type="checkbox" checked={form.delivery_available} onChange={(e) => setForm({ ...form, delivery_available: e.target.checked })} /> Delivery Available</label>
        </div>

        <h4 className="mt-16">Settlement Bank Account</h4>
        <p style={{ color: 'var(--ink-soft)', fontSize: 13 }}>Visible only to you and the platform admin team - never shown to customers.</p>
        <div className="form-row">
          <div className="form-group"><label>Account Holder Name</label><input className="form-control" value={form.bank_account_holder || ''} onChange={(e) => setForm({ ...form, bank_account_holder: e.target.value })} /></div>
          <div className="form-group"><label>Account Number</label><input className="form-control" value={form.bank_account_number || ''} onChange={(e) => setForm({ ...form, bank_account_number: e.target.value })} /></div>
        </div>
        <div className="form-group"><label>IFSC Code</label><input className="form-control" value={form.bank_ifsc || ''} onChange={(e) => setForm({ ...form, bank_ifsc: e.target.value })} /></div>

        {message && <div className="alert alert-success">{message}</div>}
        {error && <div className="alert alert-error">{error}</div>}
        <button className="btn btn-primary mt-16">Save Changes</button>
      </form>

      <div className="card">
        <h4>Verification Documents</h4>
        <p style={{ color: 'var(--ink-soft)', fontSize: 13 }}>Submitted during registration. Contact support to update these after approval.</p>
        <div className="form-row">
          <div className="form-group"><label>FSSAI Number</label><input className="form-control" value={form.fssai_number || 'Not provided'} disabled /></div>
          <div className="form-group"><label>Business Registration Number</label><input className="form-control" value={form.business_registration_number || 'Not provided'} disabled /></div>
        </div>
      </div>
    </div>
  )
}
