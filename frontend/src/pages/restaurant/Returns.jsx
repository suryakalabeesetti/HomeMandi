import { useEffect, useState } from 'react'
import api, { apiErrorMessage } from '../../services/api'

export default function RestaurantReturns() {
  const [returns, setReturns] = useState([])
  const [verifying, setVerifying] = useState(null)
  const [verifyForm, setVerifyForm] = useState({ verified_qty: 0, damaged_qty: 0, missing_qty: 0, notes: '' })
  const [error, setError] = useState('')

  const load = () => api.get('/api/containers/returns/restaurant').then((res) => setReturns(res.data))
  useEffect(() => { load() }, [])

  const act = async (id, action, body) => {
    setError('')
    try {
      await api.post(`/api/containers/returns/${id}/${action}`, body)
      load()
    } catch (e) {
      setError(apiErrorMessage(e))
    }
  }

  const startVerify = (r) => { setVerifying(r.id); setVerifyForm({ verified_qty: r.requested_qty, damaged_qty: 0, missing_qty: 0, notes: '' }) }

  const submitVerify = async (r) => {
    const total = Number(verifyForm.verified_qty) + Number(verifyForm.damaged_qty) + Number(verifyForm.missing_qty)
    if (total !== r.requested_qty) { setError(`Verified + damaged + missing must equal ${r.requested_qty}`); return }
    await act(r.id, 'verify', verifyForm)
    setVerifying(null)
  }

  return (
    <div>
      <div className="dash-header">
        <h2>Steel Thali Returns</h2>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      {returns.length === 0 ? <div className="empty-state">No return requests yet.</div> : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          {returns.map((r) => (
            <div className="card" key={r.id}>
              <div className="flex-between">
                <strong>Return #{r.id} - Order #{r.order_id}</strong>
                <span className="status-badge status-pending" style={{ textTransform: 'capitalize' }}>{r.status.replace(/_/g, ' ')}</span>
              </div>
              <p className="muted" style={{ fontSize: 13.5 }}>Requested quantity: {r.requested_qty} &middot; Requested on {new Date(r.requested_at).toLocaleString()}</p>

              {verifying === r.id ? (
                <div className="mt-16">
                  <div className="form-row">
                    <div className="form-group"><label>Verified Good Qty</label><input type="number" className="form-control" value={verifyForm.verified_qty} onChange={(e) => setVerifyForm({ ...verifyForm, verified_qty: e.target.value })} /></div>
                    <div className="form-group"><label>Damaged Qty</label><input type="number" className="form-control" value={verifyForm.damaged_qty} onChange={(e) => setVerifyForm({ ...verifyForm, damaged_qty: e.target.value })} /></div>
                    <div className="form-group"><label>Missing Qty</label><input type="number" className="form-control" value={verifyForm.missing_qty} onChange={(e) => setVerifyForm({ ...verifyForm, missing_qty: e.target.value })} /></div>
                  </div>
                  <div className="flex-between">
                    <button className="btn btn-ghost btn-sm" onClick={() => setVerifying(null)}>Cancel</button>
                    <button className="btn btn-primary btn-sm" onClick={() => submitVerify(r)}>Submit Verification</button>
                  </div>
                </div>
              ) : (
                <div className="tag-row mt-16">
                  {r.status === 'return_requested' && <button className="btn btn-outline btn-sm" onClick={() => act(r.id, 'schedule')}>Schedule Pickup</button>}
                  {(r.status === 'return_requested' || r.status === 'pickup_scheduled') && <button className="btn btn-primary btn-sm" onClick={() => act(r.id, 'collect')}>Mark Collected</button>}
                  {r.status === 'collected' && <button className="btn btn-primary btn-sm" onClick={() => startVerify(r)}>Verify Return</button>}
                  {r.status === 'verified' && <button className="btn btn-primary btn-sm" onClick={() => act(r.id, 'approve-refund')}>Approve Refund (Rs. {r.refund_amount})</button>}
                  {r.status === 'refunded' && <span className="muted" style={{ fontSize: 13 }}>Refunded Rs. {r.refund_amount}</span>}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
