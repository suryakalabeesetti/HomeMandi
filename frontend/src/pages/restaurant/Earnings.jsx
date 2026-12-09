import { useEffect, useState } from 'react'
import api from '../../services/api'

export default function RestaurantEarnings() {
  const [earnings, setEarnings] = useState(null)
  const [payments, setPayments] = useState([])

  useEffect(() => {
    api.get('/api/restaurant-dashboard/earnings').then((res) => setEarnings(res.data))
    api.get('/api/restaurant-dashboard/payments').then((res) => setPayments(res.data))
  }, [])

  const downloadCsv = async () => {
    const res = await api.get('/api/restaurant-dashboard/earnings/export', { responseType: 'blob' })
    const url = window.URL.createObjectURL(new Blob([res.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'earnings.csv')
    document.body.appendChild(link)
    link.click()
    link.remove()
  }

  if (!earnings) return <div className="spinner-wrap">Loading...</div>

  return (
    <div>
      <div className="dash-header">
        <h2>Earnings</h2>
        <button className="btn btn-outline" onClick={downloadCsv}>Export CSV</button>
      </div>
      <div className="stat-grid">
        <div className="stat-card"><div className="label">Delivered Orders</div><div className="value">{earnings.orders_counted}</div></div>
        <div className="stat-card"><div className="label">Gross Order Value</div><div className="value">Rs. {earnings.gross_order_value}</div></div>
        <div className="stat-card"><div className="label">Platform Commission</div><div className="value">Rs. {earnings.platform_commission}</div></div>
        <div className="stat-card"><div className="label">Discounts Absorbed</div><div className="value">Rs. {earnings.discounts_absorbed}</div></div>
        <div className="stat-card"><div className="label">Your Payable Amount</div><div className="value">Rs. {earnings.restaurant_payable}</div></div>
      </div>
      <div className="alert alert-info">{earnings.settlement_status}. Delivery fees and refundable steel thali deposits are never counted toward your food revenue above.</div>

      <h4 className="mt-16">Payment Transactions</h4>
      <div className="table-wrap">
        <table>
          <thead><tr><th>Order</th><th>Method</th><th>Status</th><th>Amount</th><th>Transaction ID</th><th>Date</th></tr></thead>
          <tbody>
            {payments.map((p) => (
              <tr key={p.id}>
                <td>#{p.order_id}</td>
                <td style={{ textTransform: 'uppercase' }}>{p.method}</td>
                <td><span className={`badge ${p.status === 'successful' ? 'badge-open' : p.status === 'refunded' ? 'badge-closed' : 'badge-neutral'}`}>{p.status}</span></td>
                <td>Rs. {p.amount}</td>
                <td>{p.transaction_id}</td>
                <td>{new Date(p.created_at).toLocaleDateString()}</td>
              </tr>
            ))}
            {payments.length === 0 && <tr><td colSpan={6}>No payment transactions yet.</td></tr>}
          </tbody>
        </table>
      </div>
      <p style={{ color: 'var(--ink-soft)', fontSize: 13 }}>Payment records are verified by the platform and cannot be edited by restaurant owners.</p>
    </div>
  )
}
