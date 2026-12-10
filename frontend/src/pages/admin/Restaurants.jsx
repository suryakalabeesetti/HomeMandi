import { useEffect, useState } from 'react'
import api, { apiErrorMessage } from '../../services/api'
import { queryClient, queryKeys } from '../../lib/queryClient.js'

const BLANK = { owner_full_name: '', owner_email: '', owner_phone: '', owner_password: 'Owner@123', name: '', cuisine: '', description: '', address: '', city: '', postal_code: '', cover_image: '', min_order_amount: 150 }

const STATUS_CLASS = { approved: 'badge-open', rejected: 'badge-closed', needs_info: 'badge-neutral', pending: 'badge-neutral' }

export default function AdminRestaurants() {
  const [restaurants, setRestaurants] = useState([])
  const [filter, setFilter] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState(BLANK)
  const [error, setError] = useState('')
  const [detail, setDetail] = useState(null)
  const [reasonModal, setReasonModal] = useState(null) // { id, action }
  const [reason, setReason] = useState('')

  const load = () => api.get('/api/admin/restaurants', { params: filter ? { status_filter: filter } : {} }).then((res) => setRestaurants(res.data))
  useEffect(() => { load() }, [filter])

  const handleCreate = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await api.post('/api/admin/restaurants', { ...form, min_order_amount: Number(form.min_order_amount) })
      setShowForm(false)
      setForm(BLANK)
      load()
    } catch (e2) {
      setError(apiErrorMessage(e2))
    }
  }

  // Approving/rejecting/activating a restaurant here directly changes what customers see
  // for it (or whether it shows up at all), so invalidate its cached detail and every
  // cached listing page immediately rather than waiting for staleTime to expire.
  const invalidateCustomerCache = (id) => {
    queryClient.invalidateQueries({ queryKey: queryKeys.restaurant(id) })
    queryClient.invalidateQueries({ queryKey: ['restaurants'] })
  }

  const act = async (id, action) => { await api.post(`/api/admin/restaurants/${id}/${action}`); load(); setDetail(null); invalidateCustomerCache(id) }
  const toggleActive = async (r) => { await api.put(`/api/admin/restaurants/${r.id}`, { is_active: !r.is_active }); load(); invalidateCustomerCache(r.id) }

  const openDetail = async (r) => {
    const { data } = await api.get(`/api/admin/restaurants/${r.id}`)
    setDetail(data)
  }

  const submitReason = async () => {
    const { id, action } = reasonModal
    await api.post(`/api/admin/restaurants/${id}/${action}`, { reason })
    setReasonModal(null)
    setReason('')
    load()
    setDetail(null)
    invalidateCustomerCache(id)
  }

  return (
    <div>
      <div className="dash-header">
        <h2>Restaurants</h2>
        <div style={{ display: 'flex', gap: 8 }}>
          <select className="form-control" style={{ width: 160 }} value={filter} onChange={(e) => setFilter(e.target.value)}>
            <option value="">All statuses</option>
            <option value="pending">Pending</option>
            <option value="approved">Approved</option>
            <option value="needs_info">Needs Info</option>
            <option value="rejected">Rejected</option>
          </select>
          <button className="btn btn-primary" onClick={() => setShowForm((v) => !v)}>{showForm ? 'Close' : 'Register New Restaurant'}</button>
        </div>
      </div>

      {showForm && (
        <form className="card mb-16" onSubmit={handleCreate}>
          <h4>Owner Details</h4>
          <div className="form-row">
            <div className="form-group"><label>Owner Name</label><input required className="form-control" value={form.owner_full_name} onChange={(e) => setForm({ ...form, owner_full_name: e.target.value })} /></div>
            <div className="form-group"><label>Owner Email</label><input required type="email" className="form-control" value={form.owner_email} onChange={(e) => setForm({ ...form, owner_email: e.target.value })} /></div>
          </div>
          <div className="form-row">
            <div className="form-group"><label>Owner Phone</label><input required className="form-control" value={form.owner_phone} onChange={(e) => setForm({ ...form, owner_phone: e.target.value })} /></div>
            <div className="form-group"><label>Temporary Password</label><input required className="form-control" value={form.owner_password} onChange={(e) => setForm({ ...form, owner_password: e.target.value })} /></div>
          </div>
          <h4>Restaurant Details</h4>
          <div className="form-row">
            <div className="form-group"><label>Restaurant Name</label><input required className="form-control" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></div>
            <div className="form-group"><label>Cuisine</label><input required className="form-control" value={form.cuisine} onChange={(e) => setForm({ ...form, cuisine: e.target.value })} /></div>
          </div>
          <div className="form-group"><label>Description</label><input className="form-control" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} /></div>
          <div className="form-row">
            <div className="form-group"><label>Address</label><input required className="form-control" value={form.address} onChange={(e) => setForm({ ...form, address: e.target.value })} /></div>
            <div className="form-group"><label>City</label><input required className="form-control" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} /></div>
          </div>
          <div className="form-row">
            <div className="form-group"><label>Postal Code</label><input className="form-control" value={form.postal_code} onChange={(e) => setForm({ ...form, postal_code: e.target.value })} /></div>
            <div className="form-group"><label>Minimum Order (Rs.)</label><input type="number" className="form-control" value={form.min_order_amount} onChange={(e) => setForm({ ...form, min_order_amount: e.target.value })} /></div>
          </div>
          <div className="form-group"><label>Cover Image URL</label><input className="form-control" value={form.cover_image} onChange={(e) => setForm({ ...form, cover_image: e.target.value })} /></div>
          {error && <div className="alert alert-error">{error}</div>}
          <button className="btn btn-primary">Create Restaurant (Pending Approval)</button>
        </form>
      )}

      <div className="table-wrap">
        <table>
          <thead><tr><th>Name</th><th>Cuisine</th><th>City</th><th>Status</th><th>Active</th><th></th></tr></thead>
          <tbody>
            {restaurants.map((r) => (
              <tr key={r.id}>
                <td><a href="#" onClick={(e) => { e.preventDefault(); openDetail(r) }}>{r.name}</a></td>
                <td>{r.cuisine}</td>
                <td>{r.city}</td>
                <td><span className={`badge ${STATUS_CLASS[r.status] || 'badge-neutral'}`}>{r.status}</span></td>
                <td>
                  <button className={`badge ${r.is_active ? 'badge-open' : 'badge-closed'}`} style={{ border: 'none' }} onClick={() => toggleActive(r)}>
                    {r.is_active ? 'Active' : 'Inactive'}
                  </button>
                </td>
                <td style={{ display: 'flex', gap: 8 }}>
                  {(r.status === 'pending' || r.status === 'needs_info') && <>
                    <button className="btn btn-sm btn-primary" onClick={() => act(r.id, 'approve')}>Approve</button>
                    <button className="btn btn-sm btn-outline" onClick={() => setReasonModal({ id: r.id, action: 'reject' })}>Reject</button>
                    <button className="btn btn-sm btn-ghost" onClick={() => setReasonModal({ id: r.id, action: 'request-info' })}>Request Info</button>
                  </>}
                  {r.status === 'approved' && r.is_active && (
                    <button className="btn btn-sm btn-outline" onClick={() => setReasonModal({ id: r.id, action: 'suspend' })}>Suspend</button>
                  )}
                  {r.status === 'approved' && !r.is_active && (
                    <button className="btn btn-sm btn-primary" onClick={() => act(r.id, 'reactivate')}>Reactivate</button>
                  )}
                </td>
              </tr>
            ))}
            {restaurants.length === 0 && <tr><td colSpan={6}>No restaurants found.</td></tr>}
          </tbody>
        </table>
      </div>

      {detail && (
        <div className="modal-overlay" onClick={() => setDetail(null)}>
          <div className="modal-box" style={{ maxWidth: 560 }} onClick={(e) => e.stopPropagation()}>
            <h3>{detail.name}</h3>
            <span className={`badge ${STATUS_CLASS[detail.status] || 'badge-neutral'}`}>{detail.status}</span>
            {detail.rejection_reason && <div className="alert alert-error mt-16">{detail.rejection_reason}</div>}
            <div className="form-row mt-16">
              <div><strong>Cuisine</strong><div>{detail.cuisine}</div></div>
              <div><strong>City</strong><div>{detail.city}, {detail.address}</div></div>
            </div>
            <div className="form-row mt-16">
              <div><strong>Business Phone</strong><div>{detail.business_contact_phone || '-'}</div></div>
              <div><strong>Postal Code</strong><div>{detail.postal_code || '-'}</div></div>
            </div>
            <h4 className="mt-16">Verification</h4>
            <div className="form-row">
              <div><strong>FSSAI Number</strong><div>{detail.fssai_number || 'Not provided'}</div></div>
              <div><strong>Business Reg. No.</strong><div>{detail.business_registration_number || 'Not provided'}</div></div>
            </div>
            <h4 className="mt-16">Settlement Bank Account</h4>
            <p style={{ color: 'var(--ink-soft)', fontSize: 13 }}>Sensitive - visible only here in the admin review panel.</p>
            <div className="form-row">
              <div><strong>Holder</strong><div>{detail.bank_account_holder || '-'}</div></div>
              <div><strong>Account No.</strong><div>{detail.bank_account_number || '-'}</div></div>
            </div>
            <div><strong>IFSC</strong><div>{detail.bank_ifsc || '-'}</div></div>

            <div className="flex-between mt-16">
              <button className="btn btn-ghost" onClick={() => setDetail(null)}>Close</button>
              {(detail.status === 'pending' || detail.status === 'needs_info') && (
                <div style={{ display: 'flex', gap: 8 }}>
                  <button className="btn btn-outline" onClick={() => setReasonModal({ id: detail.id, action: 'request-info' })}>Request Info</button>
                  <button className="btn btn-outline" onClick={() => setReasonModal({ id: detail.id, action: 'reject' })}>Reject</button>
                  <button className="btn btn-primary" onClick={() => act(detail.id, 'approve')}>Approve</button>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {reasonModal && (
        <div className="modal-overlay" onClick={() => setReasonModal(null)}>
          <div className="modal-box" onClick={(e) => e.stopPropagation()}>
            <h3>{reasonModal.action === 'reject' ? 'Reject application' : reasonModal.action === 'suspend' ? 'Suspend restaurant' : 'Request more information'}</h3>
            <div className="form-group"><label>Reason</label><textarea className="form-control" rows={3} value={reason} onChange={(e) => setReason(e.target.value)} /></div>
            <div className="flex-between mt-16">
              <button className="btn btn-ghost" onClick={() => setReasonModal(null)}>Cancel</button>
              <button className="btn btn-danger" onClick={submitReason}>Confirm</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
