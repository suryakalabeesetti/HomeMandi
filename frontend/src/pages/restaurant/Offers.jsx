import { useEffect, useState } from 'react'
import api, { apiErrorMessage } from '../../services/api'
import { queryClient } from '../../lib/queryClient.js'

const BLANK = { title: '', discount_type: 'percent', discount_value: '', min_order_amount: 0, max_discount_amount: '', expiry_date: '', is_active: true }

export default function RestaurantOffers() {
  const [offers, setOffers] = useState([])
  const [editing, setEditing] = useState(false)
  const [form, setForm] = useState(BLANK)
  const [error, setError] = useState('')

  const load = () => {
    api.get('/api/restaurant-dashboard/offers').then((res) => setOffers(res.data))
    // Same reasoning as the menu-management page - this doesn't know its own public
    // restaurant id, so invalidate the customer-facing offers cache broadly by prefix.
    queryClient.invalidateQueries({ queryKey: ['restaurant-offers'] })
  }
  useEffect(() => { load() }, [])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await api.post('/api/restaurant-dashboard/offers', {
        ...form,
        discount_value: Number(form.discount_value),
        min_order_amount: Number(form.min_order_amount || 0),
        max_discount_amount: form.max_discount_amount ? Number(form.max_discount_amount) : null,
        expiry_date: form.expiry_date || null,
      })
      setEditing(false)
      setForm(BLANK)
      load()
    } catch (e2) {
      setError(apiErrorMessage(e2))
    }
  }

  const toggleActive = async (o) => {
    await api.put(`/api/restaurant-dashboard/offers/${o.id}`, { is_active: !o.is_active })
    load()
  }

  const remove = async (o) => {
    if (!confirm('Delete this offer?')) return
    await api.delete(`/api/restaurant-dashboard/offers/${o.id}`)
    load()
  }

  return (
    <div>
      <div className="dash-header">
        <h2>Offers</h2>
        {!editing && <button className="btn btn-primary" onClick={() => setEditing(true)}>Create Offer</button>}
      </div>
      <p style={{ color: 'var(--ink-soft)' }}>Your own restaurant-level offers, separate from platform-wide coupons set by Home Mandi admin. Only one of an offer or a coupon applies to an order - an offer always takes precedence if both are eligible.</p>

      {editing && (
        <form className="card mb-16" onSubmit={handleSubmit}>
          <div className="form-group"><label>Title</label><input required className="form-control" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} /></div>
          <div className="form-row">
            <div className="form-group">
              <label>Discount Type</label>
              <select className="form-control" value={form.discount_type} onChange={(e) => setForm({ ...form, discount_type: e.target.value })}>
                <option value="percent">Percent off</option>
                <option value="flat">Flat amount off</option>
              </select>
            </div>
            <div className="form-group"><label>Discount Value</label><input required type="number" className="form-control" value={form.discount_value} onChange={(e) => setForm({ ...form, discount_value: e.target.value })} /></div>
          </div>
          <div className="form-row">
            <div className="form-group"><label>Minimum Order Amount (Rs.)</label><input type="number" className="form-control" value={form.min_order_amount} onChange={(e) => setForm({ ...form, min_order_amount: e.target.value })} /></div>
            <div className="form-group"><label>Max Discount Cap (Rs., optional)</label><input type="number" className="form-control" value={form.max_discount_amount} onChange={(e) => setForm({ ...form, max_discount_amount: e.target.value })} /></div>
          </div>
          <div className="form-group"><label>Expiry Date (optional)</label><input type="datetime-local" className="form-control" value={form.expiry_date} onChange={(e) => setForm({ ...form, expiry_date: e.target.value })} /></div>
          {error && <div className="alert alert-error">{error}</div>}
          <div className="flex-between">
            <button type="button" className="btn btn-ghost" onClick={() => { setEditing(false); setForm(BLANK) }}>Cancel</button>
            <button className="btn btn-primary">Save Offer</button>
          </div>
        </form>
      )}

      <div className="table-wrap">
        <table>
          <thead><tr><th>Title</th><th>Discount</th><th>Min Order</th><th>Expiry</th><th>Active</th><th></th></tr></thead>
          <tbody>
            {offers.map((o) => (
              <tr key={o.id}>
                <td>{o.title}</td>
                <td>{o.discount_type === 'percent' ? `${o.discount_value}%` : `Rs. ${o.discount_value}`}{o.max_discount_amount ? ` (cap Rs. ${o.max_discount_amount})` : ''}</td>
                <td>Rs. {o.min_order_amount}</td>
                <td>{o.expiry_date ? new Date(o.expiry_date).toLocaleDateString() : 'No expiry'}</td>
                <td>
                  <button className={`badge ${o.is_active ? 'badge-open' : 'badge-closed'}`} style={{ border: 'none' }} onClick={() => toggleActive(o)}>
                    {o.is_active ? 'Active' : 'Inactive'}
                  </button>
                </td>
                <td><button className="btn btn-ghost btn-sm" onClick={() => remove(o)}>Delete</button></td>
              </tr>
            ))}
            {offers.length === 0 && <tr><td colSpan={6}>No offers created yet.</td></tr>}
          </tbody>
        </table>
      </div>
    </div>
  )
}
