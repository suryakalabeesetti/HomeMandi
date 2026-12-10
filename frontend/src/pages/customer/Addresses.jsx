import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import api, { apiErrorMessage } from '../../services/api'
import { queryKeys } from '../../lib/queryClient.js'

const BLANK = { label: 'Home', full_name: '', phone: '', line1: '', city: '', postal_code: '', instructions: '', is_default: false }

export default function Addresses() {
  const queryClient = useQueryClient()
  const { data: addresses = [] } = useQuery({
    queryKey: queryKeys.addresses(),
    queryFn: async ({ signal }) => (await api.get('/api/addresses', { signal })).data,
  })
  const [editing, setEditing] = useState(null)
  const [form, setForm] = useState(BLANK)
  const [error, setError] = useState('')

  const invalidate = () => queryClient.invalidateQueries({ queryKey: queryKeys.addresses() })

  const startNew = () => { setEditing('new'); setForm(BLANK) }
  const startEdit = (a) => { setEditing(a.id); setForm(a) }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      if (editing === 'new') await api.post('/api/addresses', form)
      else await api.put(`/api/addresses/${editing}`, form)
      setEditing(null)
      invalidate()
    } catch (e2) {
      setError(apiErrorMessage(e2))
    }
  }

  const handleDelete = async (id) => {
    await api.delete(`/api/addresses/${id}`)
    invalidate()
  }

  return (
    <div className="container section" style={{ maxWidth: 640 }}>
      <div className="flex-between">
        <h2>My Addresses</h2>
        {!editing && <button className="btn btn-primary" onClick={startNew}>Add Address</button>}
      </div>

      {editing && (
        <form className="card mb-16" onSubmit={handleSubmit}>
          <div className="form-row">
            <div className="form-group"><label>Label</label><input className="form-control" value={form.label} onChange={(e) => setForm({ ...form, label: e.target.value })} /></div>
            <div className="form-group"><label>Full Name</label><input required className="form-control" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} /></div>
          </div>
          <div className="form-group"><label>Phone</label><input required className="form-control" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} /></div>
          <div className="form-group"><label>Address Line</label><input required className="form-control" value={form.line1} onChange={(e) => setForm({ ...form, line1: e.target.value })} /></div>
          <div className="form-row">
            <div className="form-group"><label>City</label><input required className="form-control" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} /></div>
            <div className="form-group"><label>Postal Code</label><input required className="form-control" value={form.postal_code} onChange={(e) => setForm({ ...form, postal_code: e.target.value })} /></div>
          </div>
          <div className="form-group"><label>Delivery Instructions</label><input className="form-control" value={form.instructions || ''} onChange={(e) => setForm({ ...form, instructions: e.target.value })} /></div>
          <label style={{ display: 'flex', gap: 8, marginBottom: 14 }}>
            <input type="checkbox" checked={form.is_default} onChange={(e) => setForm({ ...form, is_default: e.target.checked })} /> Set as default address
          </label>
          {error && <div className="alert alert-error">{error}</div>}
          <div className="flex-between">
            <button type="button" className="btn btn-ghost" onClick={() => setEditing(null)}>Cancel</button>
            <button className="btn btn-primary">Save Address</button>
          </div>
        </form>
      )}

      <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
        {addresses.map((a) => (
          <div key={a.id} className="card">
            <div className="flex-between">
              <strong>{a.label} {a.is_default && <span className="badge badge-neutral">Default</span>}</strong>
              <div style={{ display: 'flex', gap: 8 }}>
                <button className="btn btn-ghost btn-sm" onClick={() => startEdit(a)}>Edit</button>
                <button className="btn btn-ghost btn-sm" onClick={() => handleDelete(a.id)}>Delete</button>
              </div>
            </div>
            <p className="muted" style={{ fontSize: 13.5 }}>{a.full_name}, {a.phone}</p>
            <p className="muted" style={{ fontSize: 13.5 }}>{a.line1}, {a.city} {a.postal_code}</p>
          </div>
        ))}
        {addresses.length === 0 && !editing && <div className="empty-state">No saved addresses yet.</div>}
      </div>
    </div>
  )
}
