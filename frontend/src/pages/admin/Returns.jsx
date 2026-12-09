import { useEffect, useState } from 'react'
import api, { apiErrorMessage } from '../../services/api'

export default function AdminReturns() {
  const [returns, setReturns] = useState([])
  const [error, setError] = useState('')

  const load = () => api.get('/api/admin/returns').then((res) => setReturns(res.data))
  useEffect(() => { load() }, [])

  const approveRefund = async (id) => {
    setError('')
    try {
      await api.post(`/api/containers/returns/${id}/approve-refund`)
      load()
    } catch (e) {
      setError(apiErrorMessage(e))
    }
  }

  return (
    <div>
      <div className="dash-header"><h2>Steel Thali Returns - Platform-wide</h2></div>
      {error && <div className="alert alert-error">{error}</div>}
      <div className="table-wrap">
        <table>
          <thead><tr><th>Return #</th><th>Order</th><th>Requested</th><th>Verified</th><th>Status</th><th>Refund</th><th></th></tr></thead>
          <tbody>
            {returns.map((r) => (
              <tr key={r.id}>
                <td>#{r.id}</td>
                <td>#{r.order_id}</td>
                <td>{r.requested_qty}</td>
                <td>{r.verified_qty}</td>
                <td><span className="badge badge-neutral" style={{ textTransform: 'capitalize' }}>{r.status.replace(/_/g, ' ')}</span></td>
                <td>Rs. {r.refund_amount}</td>
                <td>{r.status === 'verified' && <button className="btn btn-primary btn-sm" onClick={() => approveRefund(r.id)}>Approve Refund</button>}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
