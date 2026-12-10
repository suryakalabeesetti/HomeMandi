import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import api, { apiErrorMessage } from '../../services/api'
import { queryKeys } from '../../lib/queryClient.js'

export default function Returns() {
  const queryClient = useQueryClient()
  const { data: containers = [] } = useQuery({
    queryKey: ['containers'],
    queryFn: async ({ signal }) => (await api.get('/api/containers/mine', { signal })).data,
  })
  const { data: returns = [] } = useQuery({
    queryKey: queryKeys.returns(),
    queryFn: async ({ signal }) => (await api.get('/api/containers/returns/mine', { signal })).data,
  })
  const [error, setError] = useState('')

  const invalidate = () => {
    queryClient.invalidateQueries({ queryKey: ['containers'] })
    queryClient.invalidateQueries({ queryKey: queryKeys.returns() })
  }

  const activeBalance = containers.filter((c) => c.status === 'issued')
  const outstanding = containers.filter((c) => c.status === 'issued').reduce((s, c) => s + c.quantity, 0)

  const handleRequest = async (container) => {
    setError('')
    try {
      await api.post('/api/containers/returns', { issued_container_id: container.id, quantity: container.quantity })
      invalidate()
    } catch (e) {
      setError(apiErrorMessage(e))
    }
  }

  return (
    <div className="container section">
      <h2>Royal Dining - Steel Thali Returns</h2>
      <div className="stat-grid">
        <div className="stat-card"><div className="label">Active Containers</div><div className="value">{outstanding}</div></div>
        <div className="stat-card"><div className="label">Return Requests</div><div className="value">{returns.length}</div></div>
        <div className="stat-card"><div className="label">Refunded</div><div className="value">{returns.filter((r) => r.status === 'refunded').length}</div></div>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      <h3 className="mt-16">Thalis Awaiting Return</h3>
      {activeBalance.length === 0 ? (
        <p className="muted">No thalis currently outstanding.</p>
      ) : (
        <div className="table-wrap mb-16">
          <table>
            <thead><tr><th>Order</th><th>Restaurant</th><th>Qty</th><th>Deposit</th><th>Issued</th><th></th></tr></thead>
            <tbody>
              {activeBalance.map((c) => (
                <tr key={c.id}>
                  <td>#{c.order_id}</td>
                  <td>{c.restaurant_name}</td>
                  <td>{c.quantity}</td>
                  <td>Rs. {c.deposit_amount}</td>
                  <td>{new Date(c.issue_date).toLocaleDateString()}</td>
                  <td><button className="btn btn-primary btn-sm" onClick={() => handleRequest(c)}>Request Return</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <h3>Return History</h3>
      {returns.length === 0 ? (
        <p className="muted">No return requests yet.</p>
      ) : (
        <div className="table-wrap">
          <table>
            <thead><tr><th>Return #</th><th>Order</th><th>Requested</th><th>Verified</th><th>Status</th><th>Refund</th></tr></thead>
            <tbody>
              {returns.map((r) => (
                <tr key={r.id}>
                  <td>#{r.id}</td>
                  <td>#{r.order_id}</td>
                  <td>{r.requested_qty}</td>
                  <td>{r.verified_qty}</td>
                  <td><span className={`status-badge status-${r.status === 'refunded' ? 'delivered' : 'pending'}`}>{r.status.replace(/_/g, ' ')}</span></td>
                  <td>Rs. {r.refund_amount}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
