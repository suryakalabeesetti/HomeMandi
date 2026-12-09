import { useEffect, useState } from 'react'
import api, { apiErrorMessage } from '../../services/api'
import OrderStatusBadge from '../../components/OrderStatusBadge.jsx'

const NEXT_ACTION = {
  pending: [['accepted', 'Accept'], ['rejected', 'Reject']],
  accepted: [['preparing', 'Mark Preparing']],
  preparing: [['ready', 'Mark Ready']],
  ready: [['out_for_delivery', 'Out for Delivery']],
  out_for_delivery: [['delivered', 'Mark Delivered']],
}

const TERMINAL_STATUSES = ['delivered', 'rejected', 'cancelled']

export default function RestaurantOrders() {
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)
  const [rejecting, setRejecting] = useState(null)
  const [reason, setReason] = useState('')
  const [error, setError] = useState('')
  const [filter, setFilter] = useState('active')

  const load = () => api.get('/api/orders/restaurant/mine').then((res) => setOrders(res.data)).finally(() => setLoading(false))
  useEffect(() => { load() }, [])

  const updateStatus = async (orderId, status, rejectionReason) => {
    setError('')
    try {
      await api.post(`/api/orders/${orderId}/status`, { status, reason: rejectionReason })
      load()
    } catch (e) {
      setError(apiErrorMessage(e))
    }
  }

  const removeFromList = async (orderId) => {
    if (!confirm('Remove this order from your list? It stays on record for earnings, reviews and the customer\'s own order history.')) return
    setError('')
    try {
      await api.post(`/api/orders/${orderId}/archive`)
      setOrders((prev) => prev.filter((o) => o.id !== orderId))
    } catch (e) {
      setError(apiErrorMessage(e))
    }
  }

  const visible = orders.filter((o) => {
    if (filter === 'active') return !['delivered', 'rejected', 'cancelled'].includes(o.status)
    if (filter === 'completed') return o.status === 'delivered'
    if (filter === 'cancelled') return ['rejected', 'cancelled'].includes(o.status)
    return true
  })

  if (loading) return <div className="spinner-wrap">Loading orders...</div>

  return (
    <div>
      <div className="dash-header"><h2>Orders</h2></div>
      <div className="tag-row">
        {['active', 'completed', 'cancelled', 'all'].map((f) => (
          <button key={f} className={`chip ${filter === f ? 'active' : ''}`} onClick={() => setFilter(f)} style={{ textTransform: 'capitalize' }}>{f}</button>
        ))}
      </div>
      {error && <div className="alert alert-error">{error}</div>}

      {visible.length === 0 ? <div className="empty-state">No orders in this view.</div> : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          {visible.map((o) => (
            <div className="card" key={o.id}>
              <div className="flex-between">
                <div>
                  <strong>Order #{o.id}</strong>
                  <div className="muted" style={{ fontSize: 12.5 }}>{new Date(o.placed_at).toLocaleString()}</div>
                </div>
                <OrderStatusBadge status={o.status} />
              </div>
              <div className="mt-16" style={{ fontSize: 13.5 }}>
                {o.items.map((i) => <div key={i.id}>{i.name_snapshot} x {i.quantity}{i.customization ? ` (${i.customization})` : ''}</div>)}
              </div>
              <div className="flex-between mt-16" style={{ fontSize: 13.5 }}>
                <span>{o.delivery_name} - {o.delivery_phone}</span>
                <strong>Rs. {o.total_amount}</strong>
              </div>
              <p className="muted" style={{ fontSize: 12.5 }}>{o.delivery_line1}, {o.delivery_city} {o.delivery_postal_code}</p>

              {rejecting === o.id ? (
                <div className="mt-16">
                  <input className="form-control mb-16" placeholder="Reason for rejection" value={reason} onChange={(e) => setReason(e.target.value)} />
                  <div className="flex-between">
                    <button className="btn btn-ghost btn-sm" onClick={() => setRejecting(null)}>Cancel</button>
                    <button className="btn btn-danger btn-sm" onClick={() => { updateStatus(o.id, 'rejected', reason || 'Unable to fulfil this order'); setRejecting(null) }}>Confirm Reject</button>
                  </div>
                </div>
              ) : TERMINAL_STATUSES.includes(o.status) ? (
                <div className="tag-row mt-16">
                  <button className="btn btn-sm btn-outline" onClick={() => removeFromList(o.id)}>Remove from list</button>
                </div>
              ) : (
                <div className="tag-row mt-16">
                  {(NEXT_ACTION[o.status] || []).map(([status, label]) => (
                    <button
                      key={status}
                      className={`btn btn-sm ${status === 'rejected' ? 'btn-outline' : 'btn-primary'}`}
                      onClick={() => status === 'rejected' ? setRejecting(o.id) : updateStatus(o.id, status)}
                    >
                      {label}
                    </button>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
