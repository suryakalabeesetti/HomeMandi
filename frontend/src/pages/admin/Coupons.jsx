import { useEffect, useState } from 'react'
import api, { apiErrorMessage } from '../../services/api'

const BLANK = { code: '', discount_type: 'percent', discount_value: '', min_order_amount: 0, max_discount_amount: '', usage_limit: '', is_active: true }

export default function AdminCoupons() {
  const [coupons, setCoupons] = useState([])
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState(BLANK)
  const [error, setError] = useState('')

  const load = () => api.get('/api/admin/coupons').then((res) => setCoupons(res.data))
  useEffect(() => { load() }, [])

  const handleCreate = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await api.post('/api/admin/coupons', {
        ...form,
        discount_value: Number(form.discount_value),
        min_order_amount: Number(form.min_order_amount || 0),
        max_discount_amount: form.max_discount_amount ? Number(form.max_discount_amount) : null,
        usage_limit: form.usage_limit ? Number(form.usage_limit) : null,
      })
      setShowForm(false)
      setForm(BLANK)
      load()
    } catch (e2) {
      setError(apiErrorMessage(e2))
    }
  }

  const toggle = async (c) => { await api.put(`/api/admin/coupons/${c.id}`, { is_active: !c.is_active }); load() }
  const remove = async (c) => { await api.delete(`/api/admin/coupons/${c.id}`); load() }

  return (
    <div>
      <div className="dash-header">
        <h2>Coupons</h2>
        <button className="btn btn-primary" onClick={() => setShowForm((v) => !v)}>{showForm ? 'Close' : 'Create Coupon'}</button>
      </div>

      {showForm && (
        <form className="card mb-16" onSubmit={handleCreate}>
          <div className="form-row">
            <div className="form-group"><label>Code</label><input required className="form-control" value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value.toUpperCase() })} /></div>
            <div className="form-group">
              <label>Discount Type</label>
              <select className="form-control" value={form.discount_type} onChange={(e) => setForm({ ...form, discount_type: e.target.value })}>
                <option value="percent">Percentage</option>
                <option value="flat">Flat Amount</option>
              </select>
            </div>
          </div>
          <div className="form-row">
            <div className="form-group"><label>Discount Value</label><input required type="number" className="form-control" value={form.discount_value} onChange={(e) => setForm({ ...form, discount_value: e.target.value })} /></div>
            <div className="form-group"><label>Min Order Amount</label><input type="number" className="form-control" value={form.min_order_amount} onChange={(e) => setForm({ ...form, min_order_amount: e.target.value })} /></div>
          </div>
          <div className="form-row">
            <div className="form-group"><label>Max Discount (optional)</label><input type="number" className="form-control" value={form.max_discount_amount} onChange={(e) => setForm({ ...form, max_discount_amount: e.target.value })} /></div>
            <div className="form-group"><label>Usage Limit (optional)</label><input type="number" className="form-control" value={form.usage_limit} onChange={(e) => setForm({ ...form, usage_limit: e.target.value })} /></div>
          </div>
          {error && <div className="alert alert-error">{error}</div>}
          <button className="btn btn-primary">Create Coupon</button>
        </form>
      )}

      <div className="table-wrap">
        <table>
          <thead><tr><th>Code</th><th>Type</th><th>Value</th><th>Min Order</th><th>Used</th><th>Status</th><th></th></tr></thead>
          <tbody>
            {coupons.map((c) => (
              <tr key={c.id}>
                <td>{c.code}</td>
                <td>{c.discount_type}</td>
                <td>{c.discount_type === 'percent' ? `${c.discount_value}%` : `Rs. ${c.discount_value}`}</td>
                <td>Rs. {c.min_order_amount}</td>
                <td>{c.used_count}{c.usage_limit ? ` / ${c.usage_limit}` : ''}</td>
                <td><button className={`badge ${c.is_active ? 'badge-open' : 'badge-closed'}`} style={{ border: 'none' }} onClick={() => toggle(c)}>{c.is_active ? 'Active' : 'Inactive'}</button></td>
                <td><button className="btn btn-ghost btn-sm" onClick={() => remove(c)}>Delete</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
