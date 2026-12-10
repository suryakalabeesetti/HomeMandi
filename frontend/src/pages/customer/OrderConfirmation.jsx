import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api from '../../services/api'
import OrderStatusBadge from '../../components/OrderStatusBadge.jsx'
import { queryKeys } from '../../lib/queryClient.js'

export default function OrderConfirmation() {
  const { id } = useParams()
  // Same cache key as the order-tracking page - navigating there next is instant.
  const { data: order } = useQuery({
    queryKey: queryKeys.order(id),
    queryFn: async ({ signal }) => (await api.get(`/api/orders/${id}`, { signal })).data,
  })

  if (!order) return <div className="spinner-wrap">Loading...</div>

  return (
    <div className="container section" style={{ maxWidth: 640 }}>
      <div className="card text-center">
        <div style={{ fontSize: 46 }}>🎉</div>
        <h2>Order Placed Successfully!</h2>
        <p className="muted">Your order #{order.id} from {order.restaurant_name} has been received.</p>
        <OrderStatusBadge status={order.status} />
        <div style={{ marginTop: 20, textAlign: 'left' }}>
          <div className="flex-between"><span>Total Paid</span><strong>Rs. {order.total_amount}</strong></div>
          <div className="flex-between"><span>Steel Thali Deposit</span><span>Rs. {order.thali_deposit_total}</span></div>
          <div className="flex-between"><span>Delivery Address</span><span style={{ textAlign: 'right' }}>{order.delivery_line1}, {order.delivery_city}</span></div>
        </div>
        <div className="flex-between mt-16">
          <Link to="/orders" className="btn btn-outline">View My Orders</Link>
          <Link to={`/orders/${order.id}`} className="btn btn-primary">Track Order</Link>
        </div>
      </div>
    </div>
  )
}
