import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../../services/api'
import OrderStatusBadge from '../../components/OrderStatusBadge.jsx'

export default function Orders() {
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => { api.get('/api/orders/mine').then((res) => setOrders(res.data)).finally(() => setLoading(false)) }, [])

  if (loading) return <div className="spinner-wrap">Loading orders...</div>
  if (orders.length === 0) return <div className="container section empty-state"><h3>No orders yet</h3><Link className="btn btn-primary mt-16" to="/restaurants">Order Now</Link></div>

  return (
    <div className="container section">
      <h2>My Orders</h2>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 14, marginTop: 20 }}>
        {orders.map((o) => (
          <Link to={`/orders/${o.id}`} key={o.id} className="card" style={{ display: 'block' }}>
            <div className="flex-between">
              <div>
                <strong>{o.restaurant_name}</strong>
                <div className="muted" style={{ fontSize: 12.5 }}>Order #{o.id} &middot; {new Date(o.placed_at).toLocaleString()}</div>
              </div>
              <OrderStatusBadge status={o.status} />
            </div>
            <div className="flex-between mt-16">
              <span className="muted" style={{ fontSize: 13 }}>{o.items.length} item(s)</span>
              <strong>Rs. {o.total_amount}</strong>
            </div>
          </Link>
        ))}
      </div>
    </div>
  )
}
