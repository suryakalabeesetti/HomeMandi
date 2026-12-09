import { useEffect, useState } from 'react'
import api from '../../services/api'
import OrderStatusBadge from '../../components/OrderStatusBadge.jsx'

export default function AdminOrders() {
  const [orders, setOrders] = useState([])

  useEffect(() => { api.get('/api/admin/orders').then((res) => setOrders(res.data)) }, [])

  return (
    <div>
      <div className="dash-header"><h2>All Orders</h2></div>
      <div className="table-wrap">
        <table>
          <thead><tr><th>#</th><th>Restaurant</th><th>Items</th><th>Total</th><th>Commission</th><th>Status</th><th>Placed</th></tr></thead>
          <tbody>
            {orders.map((o) => (
              <tr key={o.id}>
                <td>#{o.id}</td>
                <td>{o.restaurant_name}</td>
                <td>{o.items.length}</td>
                <td>Rs. {o.total_amount}</td>
                <td>Rs. {o.commission_amount}</td>
                <td><OrderStatusBadge status={o.status} /></td>
                <td>{new Date(o.placed_at).toLocaleDateString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
