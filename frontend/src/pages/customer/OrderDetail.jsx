import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import api, { apiErrorMessage } from '../../services/api'
import OrderStatusBadge from '../../components/OrderStatusBadge.jsx'
import { queryKeys } from '../../lib/queryClient.js'

const STEPS = ['pending', 'accepted', 'preparing', 'ready', 'out_for_delivery', 'delivered']

export default function OrderDetail() {
  const { id } = useParams()
  const queryClient = useQueryClient()
  const [cancelReason, setCancelReason] = useState('')
  const [showCancel, setShowCancel] = useState(false)
  const [error, setError] = useState('')
  const [reviewForm, setReviewForm] = useState({ rating: 5, comment: '' })
  const [reviewError, setReviewError] = useState('')

  // Polls every 10s for live status (preparing -> out for delivery -> delivered, etc.) -
  // this still renders the last-known order instantly from cache on revisit.
  const { data: order } = useQuery({
    queryKey: queryKeys.order(id),
    queryFn: async ({ signal }) => (await api.get(`/api/orders/${id}`, { signal })).data,
    refetchInterval: 10_000,
  })
  const { data: payment } = useQuery({
    queryKey: ['order-payment', id],
    queryFn: async ({ signal }) => (await api.get(`/api/payments/order/${id}`, { signal })).data,
    retry: false,
    throwOnError: false,
  })
  const { data: review } = useQuery({
    queryKey: ['order-review', id],
    queryFn: async ({ signal }) => (await api.get(`/api/orders/${id}/review`, { signal })).data,
    retry: false,
    throwOnError: false,
  })

  const invalidateOrder = () => {
    queryClient.invalidateQueries({ queryKey: queryKeys.order(id) })
    queryClient.invalidateQueries({ queryKey: ['order-review', id] })
    queryClient.invalidateQueries({ queryKey: queryKeys.orders() })
  }

  const submitReview = async () => {
    setReviewError('')
    try {
      await api.post(`/api/orders/${id}/review`, reviewForm)
      invalidateOrder()
    } catch (e) {
      setReviewError(apiErrorMessage(e))
    }
  }

  const handleCancel = async () => {
    setError('')
    try {
      await api.post(`/api/orders/${id}/cancel`, { reason: cancelReason || 'Changed my mind' })
      setShowCancel(false)
      invalidateOrder()
    } catch (e) {
      setError(apiErrorMessage(e))
    }
  }

  if (!order) return <div className="spinner-wrap">Loading...</div>

  const stepIndex = STEPS.indexOf(order.status)
  const cancellable = ['pending', 'accepted'].includes(order.status)

  return (
    <div className="container section" style={{ maxWidth: 720 }}>
      <div className="flex-between">
        <h2>Order #{order.id}</h2>
        <OrderStatusBadge status={order.status} />
      </div>
      <p className="muted">{order.restaurant_name} &middot; Placed {new Date(order.placed_at).toLocaleString()}</p>

      {!['rejected', 'cancelled'].includes(order.status) && (
        <div className="card mb-16" style={{ display: 'flex', justifyContent: 'space-between', gap: 6 }}>
          {STEPS.map((s, i) => (
            <div key={s} style={{ textAlign: 'center', flex: 1, opacity: i <= stepIndex ? 1 : 0.35 }}>
              <div style={{ width: 12, height: 12, borderRadius: '50%', background: i <= stepIndex ? 'var(--primary)' : '#ddd', margin: '0 auto 6px' }} />
              <div style={{ fontSize: 11, textTransform: 'capitalize' }}>{s.replace(/_/g, ' ')}</div>
            </div>
          ))}
        </div>
      )}

      {order.status === 'rejected' && <div className="alert alert-error">Order rejected: {order.rejection_reason}</div>}
      {order.status === 'cancelled' && <div className="alert alert-error">Order cancelled: {order.cancel_reason}</div>}

      <div className="card mb-16">
        <h4>Items</h4>
        {order.items.map((i) => (
          <div key={i.id} className="flex-between" style={{ fontSize: 13.5 }}>
            <span>{i.name_snapshot} x {i.quantity}{i.customization ? ` (${i.customization})` : ''}</span>
            <span>Rs. {i.item_subtotal}</span>
          </div>
        ))}
        <hr style={{ margin: '10px 0', border: 'none', borderTop: '1px solid var(--border)' }} />
        <div className="flex-between"><span>Subtotal</span><span>Rs. {order.subtotal}</span></div>
        <div className="flex-between"><span>Discount</span><span>- Rs. {order.discount_amount}</span></div>
        <div className="flex-between"><span>Delivery Fee</span><span>Rs. {order.delivery_fee}</span></div>
        <div className="flex-between"><span>Steel Thali Deposit</span><span>Rs. {order.thali_deposit_total}</span></div>
        <div className="flex-between" style={{ fontWeight: 700 }}><span>Total</span><span>Rs. {order.total_amount}</span></div>
      </div>

      <div className="card mb-16">
        <h4>Delivery & Payment</h4>
        <p style={{ fontSize: 13.5 }}>{order.delivery_name} &middot; {order.delivery_phone}</p>
        <p style={{ fontSize: 13.5 }}>{order.delivery_line1}, {order.delivery_city} {order.delivery_postal_code}</p>
        {payment && <p style={{ fontSize: 13.5 }}>Payment: <strong>{payment.method.toUpperCase()}</strong> - {payment.status}</p>}
        {order.loyalty_points_earned > 0 && <p style={{ fontSize: 13.5 }}>Loyalty points earned: +{order.loyalty_points_earned}</p>}
      </div>

      {order.status === 'delivered' && (
        <div className="card mb-16">
          <h4>Rate your order</h4>
          {review ? (
            <>
              <div style={{ color: 'var(--accent)' }}>{'★'.repeat(review.rating)}{'☆'.repeat(5 - review.rating)}</div>
              {review.comment && <p style={{ fontSize: 13.5 }}>{review.comment}</p>}
              {review.owner_response && <div className="alert alert-info mt-16"><strong>Restaurant's response:</strong> {review.owner_response}</div>}
            </>
          ) : (
            <>
              <div style={{ display: 'flex', gap: 6, marginBottom: 10 }}>
                {[1, 2, 3, 4, 5].map((n) => (
                  <button key={n} type="button" onClick={() => setReviewForm({ ...reviewForm, rating: n })} style={{ background: 'none', border: 'none', cursor: 'pointer', fontSize: 22, color: n <= reviewForm.rating ? 'var(--accent)' : '#ccc' }}>★</button>
                ))}
              </div>
              <textarea className="form-control mb-16" rows={2} placeholder="Tell us about your experience (optional)" value={reviewForm.comment} onChange={(e) => setReviewForm({ ...reviewForm, comment: e.target.value })} />
              {reviewError && <div className="alert alert-error">{reviewError}</div>}
              <button className="btn btn-primary" onClick={submitReview}>Submit Review</button>
            </>
          )}
        </div>
      )}

      {error && <div className="alert alert-error">{error}</div>}

      {cancellable && (
        showCancel ? (
          <div className="card">
            <label>Reason for cancellation</label>
            <input className="form-control mb-16" value={cancelReason} onChange={(e) => setCancelReason(e.target.value)} />
            <div className="flex-between">
              <button className="btn btn-ghost" onClick={() => setShowCancel(false)}>Back</button>
              <button className="btn btn-danger" onClick={handleCancel}>Confirm Cancellation</button>
            </div>
          </div>
        ) : (
          <button className="btn btn-outline" onClick={() => setShowCancel(true)}>Cancel Order</button>
        )
      )}
    </div>
  )
}
