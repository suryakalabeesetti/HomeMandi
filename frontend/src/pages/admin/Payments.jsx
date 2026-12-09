import { useEffect, useState } from 'react'
import api from '../../services/api'

export default function AdminPayments() {
  const [payments, setPayments] = useState([])
  const [refunds, setRefunds] = useState([])
  const [tab, setTab] = useState('payments')

  useEffect(() => {
    api.get('/api/admin/payments').then((res) => setPayments(res.data))
    api.get('/api/admin/refunds').then((res) => setRefunds(res.data))
  }, [])

  return (
    <div>
      <div className="dash-header"><h2>Payments</h2></div>
      <div className="tag-row">
        <button className={`chip ${tab === 'payments' ? 'active' : ''}`} onClick={() => setTab('payments')}>Payments</button>
        <button className={`chip ${tab === 'refunds' ? 'active' : ''}`} onClick={() => setTab('refunds')}>Refunds</button>
      </div>

      {tab === 'payments' ? (
        <div className="table-wrap">
          <table>
            <thead><tr><th>Order</th><th>Method</th><th>Amount</th><th>Status</th><th>Transaction ID</th><th>Date</th></tr></thead>
            <tbody>
              {payments.map((p) => (
                <tr key={p.id}>
                  <td>#{p.order_id}</td>
                  <td style={{ textTransform: 'uppercase' }}>{p.method}</td>
                  <td>Rs. {p.amount}</td>
                  <td><span className={`badge ${p.status === 'successful' ? 'badge-open' : p.status === 'failed' ? 'badge-closed' : 'badge-neutral'}`}>{p.status}</span></td>
                  <td style={{ fontFamily: 'monospace', fontSize: 12 }}>{p.transaction_id}</td>
                  <td>{new Date(p.created_at).toLocaleDateString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="table-wrap">
          <table>
            <thead><tr><th>Refund ID</th><th>Reason</th><th>Amount</th><th>Status</th><th>Transaction ID</th><th>Date</th></tr></thead>
            <tbody>
              {refunds.map((r) => (
                <tr key={r.id}>
                  <td>#{r.id}</td>
                  <td>{r.reason}</td>
                  <td>Rs. {r.amount}</td>
                  <td><span className="badge badge-open">{r.status}</span></td>
                  <td style={{ fontFamily: 'monospace', fontSize: 12 }}>{r.transaction_id}</td>
                  <td>{new Date(r.created_at).toLocaleDateString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
