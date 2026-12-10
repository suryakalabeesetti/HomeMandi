import { useEffect, useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import api, { apiErrorMessage } from '../../services/api'
import { useCart } from '../../context/CartContext.jsx'
import { useAuth } from '../../context/AuthContext.jsx'
import ImageWithFallback from '../../components/ImageWithFallback.jsx'

export default function Cart() {
  const { cart, updateQuantity, removeItem, clearCart } = useCart()
  const { user } = useAuth()
  const navigate = useNavigate()
  const [couponCode, setCouponCode] = useState('')
  const [wantsThali, setWantsThali] = useState(true)
  const [breakdown, setBreakdown] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const refreshBreakdown = async () => {
    if (!cart.restaurant || cart.items.length === 0) { setBreakdown(null); return }
    setLoading(true)
    setError('')
    try {
      const { data } = await api.post('/api/cart/validate', {
        restaurant_id: cart.restaurant.id,
        items: cart.items.map((i) => ({ menu_item_id: i.menu_item_id, quantity: i.quantity, serving_size: i.serving_size, customization: i.customization })),
        coupon_code: couponCode || null,
        wants_steel_thali: wantsThali,
      })
      setBreakdown(data)
    } catch (e) {
      setError(apiErrorMessage(e))
      setBreakdown(null)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { refreshBreakdown() }, [cart, wantsThali]) // eslint-disable-line react-hooks/exhaustive-deps

  const handleApplyCoupon = (e) => { e.preventDefault(); refreshBreakdown() }

  const handleCheckout = () => {
    if (!user) { navigate('/login', { state: { from: '/checkout' } }); return }
    navigate('/checkout', { state: { couponCode, wantsThali } })
  }

  if (!cart.restaurant || cart.items.length === 0) {
    return (
      <div className="container section empty-state">
        <h3>Your cart is empty</h3>
        <p className="muted">Browse restaurants and add some delicious mandi to get started.</p>
        <Link to="/restaurants" className="btn btn-primary mt-16">Browse Restaurants</Link>
      </div>
    )
  }

  return (
    <div className="container section">
      <h2>Your Cart - {cart.restaurant.name}</h2>
      <div style={{ display: 'flex', gap: 26, alignItems: 'flex-start', flexWrap: 'wrap', marginTop: 20 }}>
        <div style={{ flex: 2, minWidth: 300, display: 'flex', flexDirection: 'column', gap: 12 }}>
          {cart.items.map((item) => (
            <div key={`${item.menu_item_id}-${item.customization}`} className="card" style={{ display: 'flex', gap: 14, alignItems: 'center' }}>
              <ImageWithFallback src={item.image} alt={item.name} style={{ width: 64, height: 64, borderRadius: 8, objectFit: 'cover' }} />
              <div style={{ flex: 1 }}>
                <strong>{item.name}</strong>
                {item.customization && <div className="muted" style={{ fontSize: 12.5 }}>{item.customization}</div>}
                <div className="muted" style={{ fontSize: 13 }}>Rs. {item.price} x {item.quantity}</div>
              </div>
              <div className="stepper">
                <button onClick={() => updateQuantity(item.menu_item_id, item.customization, item.quantity - 1)}>-</button>
                <span>{item.quantity}</span>
                <button onClick={() => updateQuantity(item.menu_item_id, item.customization, item.quantity + 1)}>+</button>
              </div>
              <button className="btn btn-ghost btn-sm" onClick={() => removeItem(item.menu_item_id, item.customization)}>Remove</button>
            </div>
          ))}
          <button className="btn btn-outline btn-sm" style={{ alignSelf: 'flex-start' }} onClick={clearCart}>Clear Cart</button>
        </div>

        <div style={{ flex: 1, minWidth: 300 }}>
          <div className="card">
            <h4>Royal Dining - Smart Return</h4>
            <p className="muted" style={{ fontSize: 13 }}>
              Enjoy your food in reusable steel thalis. Return the thalis after dining and receive your eligible refundable deposit.
            </p>
            <label style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 13.5, fontWeight: 600 }}>
              <input type="checkbox" checked={wantsThali} onChange={(e) => setWantsThali(e.target.checked)} />
              Use reusable steel thalis for this order
            </label>

            <form onSubmit={handleApplyCoupon} style={{ display: 'flex', gap: 8, marginTop: 16 }}>
              <input className="form-control" placeholder="Coupon code" value={couponCode} onChange={(e) => setCouponCode(e.target.value.toUpperCase())} />
              <button className="btn btn-outline" type="submit">Apply</button>
            </form>

            {error && <div className="alert alert-error mt-16">{error}</div>}
            {breakdown?.coupon_error && <div className="alert alert-error mt-16">{breakdown.coupon_error}</div>}
            {breakdown?.coupon_applied && <div className="alert alert-success mt-16">Coupon {breakdown.coupon_applied} applied!</div>}

            {breakdown && (
              <div style={{ marginTop: 18, fontSize: 14 }}>
                <div className="flex-between"><span>Subtotal</span><span>Rs. {breakdown.subtotal}</span></div>
                <div className="flex-between"><span>Discount</span><span>- Rs. {breakdown.discount_amount}</span></div>
                <div className="flex-between"><span>Delivery Fee</span><span>Rs. {breakdown.delivery_fee}</span></div>
                {wantsThali && (
                  <div className="flex-between">
                    <span>Steel Thali Deposit ({breakdown.thali_container_count} x Rs. {breakdown.thali_deposit_per_container})</span>
                    <span>Rs. {breakdown.thali_deposit_total}</span>
                  </div>
                )}
                <hr style={{ margin: '10px 0', border: 'none', borderTop: '1px solid var(--border)' }} />
                <div className="flex-between" style={{ fontWeight: 700, fontSize: 16 }}>
                  <span>Total Payable</span><span>Rs. {breakdown.total_amount}</span>
                </div>
              </div>
            )}

            <button className="btn btn-primary btn-block mt-16" disabled={loading || !breakdown} onClick={handleCheckout}>
              Proceed to Checkout
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
