import { useEffect, useState } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api, { apiErrorMessage } from '../../services/api'
import { useCart } from '../../context/CartContext.jsx'
import { useAuth } from '../../context/AuthContext.jsx'
import { queryKeys } from '../../lib/queryClient.js'

const PAYMENT_METHODS = [
  { value: 'demo_online', label: 'Demo Online Payment' },
  { value: 'upi', label: 'UPI' },
  { value: 'debit_card', label: 'Debit Card' },
  { value: 'credit_card', label: 'Credit Card' },
  { value: 'cod', label: 'Cash on Delivery' },
]

export default function Checkout() {
  const { cart, clearCart } = useCart()
  const { user } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()

  const [addresses, setAddresses] = useState([])
  const [selectedAddressId, setSelectedAddressId] = useState(null)
  const [form, setForm] = useState({ delivery_name: user?.full_name || '', delivery_phone: user?.phone || '', delivery_line1: '', delivery_city: '', delivery_postal_code: '', delivery_instructions: '' })
  const [couponCode] = useState(location.state?.couponCode || '')
  const [wantsThali] = useState(location.state?.wantsThali ?? true)
  // Same cache key as the restaurant menu page's offers query - if the customer just came
  // from there, this is already cached and renders instantly with no extra request.
  const { data: offers = [] } = useQuery({
    queryKey: queryKeys.restaurantOffers(cart.restaurant?.id),
    queryFn: async ({ signal }) => (await api.get(`/api/restaurants/${cart.restaurant.id}/offers`, { signal })).data,
    enabled: !!cart.restaurant,
    staleTime: 60_000,
    retry: false,
    throwOnError: false,
  })
  const [offerId, setOfferId] = useState(null)
  const [breakdown, setBreakdown] = useState(null)
  const [paymentMethod, setPaymentMethod] = useState('demo_online')
  const [acknowledged, setAcknowledged] = useState(false)
  const [error, setError] = useState('')
  const [placing, setPlacing] = useState(false)

  const refreshBreakdown = () => {
    api.post('/api/cart/validate', {
      restaurant_id: cart.restaurant.id,
      items: cart.items.map((i) => ({ menu_item_id: i.menu_item_id, quantity: i.quantity, serving_size: i.serving_size, customization: i.customization })),
      coupon_code: offerId ? null : (couponCode || null),
      offer_id: offerId,
      wants_steel_thali: wantsThali,
    }).then((res) => setBreakdown(res.data))
  }

  useEffect(() => {
    if (!cart.restaurant || cart.items.length === 0) { navigate('/cart'); return }
    api.get('/api/addresses').then((res) => {
      setAddresses(res.data)
      const def = res.data.find((a) => a.is_default) || res.data[0]
      if (def) applyAddress(def)
    })
    refreshBreakdown()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  useEffect(() => {
    if (cart.restaurant) refreshBreakdown()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [offerId])

  const applyAddress = (addr) => {
    setSelectedAddressId(addr.id)
    setForm((f) => ({ ...f, delivery_name: addr.full_name, delivery_phone: addr.phone, delivery_line1: addr.line1, delivery_city: addr.city, delivery_postal_code: addr.postal_code, delivery_instructions: addr.instructions || '' }))
  }

  const handleChange = (e) => setForm((f) => ({ ...f, [e.target.name]: e.target.value }))

  const handlePlaceOrder = async (e) => {
    e.preventDefault()
    setError('')
    if (!acknowledged) { setError('Please acknowledge the Smart Return thali policy before placing your order.'); return }
    setPlacing(true)
    try {
      const { data } = await api.post('/api/orders/checkout', {
        restaurant_id: cart.restaurant.id,
        items: cart.items.map((i) => ({ menu_item_id: i.menu_item_id, quantity: i.quantity, serving_size: i.serving_size, customization: i.customization })),
        coupon_code: offerId ? null : (couponCode || null),
        offer_id: offerId,
        wants_steel_thali: wantsThali,
        address_id: selectedAddressId,
        ...form,
        payment_method: paymentMethod,
      })
      clearCart()
      navigate(`/order-confirmation/${data.id}`)
    } catch (e2) {
      setError(apiErrorMessage(e2))
    } finally {
      setPlacing(false)
    }
  }

  if (!cart.restaurant) return null

  return (
    <div className="container section">
      <h2>Checkout</h2>
      <form onSubmit={handlePlaceOrder} style={{ display: 'flex', gap: 26, flexWrap: 'wrap', marginTop: 20 }}>
        <div style={{ flex: 2, minWidth: 320 }}>
          <div className="card mb-16">
            <h4>Delivery Details</h4>
            {addresses.length > 0 && (
              <div className="tag-row">
                {addresses.map((a) => (
                  <button type="button" key={a.id} className={`chip ${selectedAddressId === a.id ? 'active' : ''}`} onClick={() => applyAddress(a)}>
                    {a.label}
                  </button>
                ))}
              </div>
            )}
            <div className="form-row">
              <div className="form-group"><label>Full Name</label><input required className="form-control" name="delivery_name" value={form.delivery_name} onChange={handleChange} /></div>
              <div className="form-group"><label>Phone</label><input required className="form-control" name="delivery_phone" value={form.delivery_phone} onChange={handleChange} /></div>
            </div>
            <div className="form-group"><label>Address</label><input required className="form-control" name="delivery_line1" value={form.delivery_line1} onChange={handleChange} /></div>
            <div className="form-row">
              <div className="form-group"><label>City</label><input required className="form-control" name="delivery_city" value={form.delivery_city} onChange={handleChange} /></div>
              <div className="form-group"><label>Postal Code</label><input required className="form-control" name="delivery_postal_code" value={form.delivery_postal_code} onChange={handleChange} /></div>
            </div>
            <div className="form-group"><label>Delivery Instructions (optional)</label><input className="form-control" name="delivery_instructions" value={form.delivery_instructions} onChange={handleChange} /></div>
          </div>

          {offers.length > 0 && (
            <div className="card mb-16">
              <h4>Restaurant Offers</h4>
              <div className="tag-row">
                <button type="button" className={`chip ${!offerId ? 'active' : ''}`} onClick={() => setOfferId(null)}>No offer</button>
                {offers.map((o) => (
                  <button type="button" key={o.id} className={`chip ${offerId === o.id ? 'active' : ''}`} onClick={() => setOfferId(o.id)}>
                    {o.title} ({o.discount_type === 'percent' ? `${o.discount_value}%` : `Rs. ${o.discount_value}`} off)
                  </button>
                ))}
              </div>
            </div>
          )}

          <div className="card mb-16">
            <h4>Payment Method</h4>
            <div className="tag-row">
              {PAYMENT_METHODS.map((m) => (
                <button type="button" key={m.value} className={`chip ${paymentMethod === m.value ? 'active' : ''}`} onClick={() => setPaymentMethod(m.value)}>
                  {m.label}
                </button>
              ))}
            </div>
            <p className="muted" style={{ fontSize: 12.5 }}>
              This is a demo payment provider. No real money is transferred - card and UPI details are never collected.
            </p>
          </div>

          {wantsThali && (
            <div className="thali-box mb-16">
              <h4>Royal Dining - Smart Return Acknowledgement</h4>
              <p className="muted" style={{ fontSize: 13.5 }}>
                Your order will be served in {breakdown?.thali_container_count || 0} reusable steel thali(s), with a refundable
                deposit of Rs. {breakdown?.thali_deposit_total}. Return the thali(s) after dining via the "Returns" section of your
                account to receive your eligible refund.
              </p>
              <label style={{ display: 'flex', gap: 8, fontSize: 13.5, fontWeight: 600 }}>
                <input type="checkbox" checked={acknowledged} onChange={(e) => setAcknowledged(e.target.checked)} />
                I understand the steel thali deposit and return policy.
              </label>
            </div>
          )}

          {error && <div className="alert alert-error">{error}</div>}
          <button className="btn btn-primary btn-block" disabled={placing || !breakdown}>
            {placing ? 'Placing order...' : `Place Order - Rs. ${breakdown?.total_amount ?? ''}`}
          </button>
        </div>

        <div style={{ flex: 1, minWidth: 280 }}>
          <div className="card">
            <h4>Order Summary</h4>
            <p className="muted" style={{ fontSize: 13.5 }}>{cart.restaurant.name}</p>
            {cart.items.map((item) => (
              <div key={`${item.menu_item_id}-${item.customization}`} className="flex-between" style={{ fontSize: 13.5 }}>
                <span>{item.name} x {item.quantity}</span>
                <span>Rs. {(item.price * item.quantity).toFixed(2)}</span>
              </div>
            ))}
            {breakdown && (
              <div style={{ marginTop: 14, fontSize: 14 }}>
                <hr style={{ margin: '10px 0', border: 'none', borderTop: '1px solid var(--border)' }} />
                <div className="flex-between"><span>Subtotal</span><span>Rs. {breakdown.subtotal}</span></div>
                <div className="flex-between"><span>Discount</span><span>- Rs. {breakdown.discount_amount}</span></div>
                <div className="flex-between"><span>Delivery Fee</span><span>Rs. {breakdown.delivery_fee}</span></div>
                {wantsThali && <div className="flex-between"><span>Thali Deposit</span><span>Rs. {breakdown.thali_deposit_total}</span></div>}
                <hr style={{ margin: '10px 0', border: 'none', borderTop: '1px solid var(--border)' }} />
                <div className="flex-between" style={{ fontWeight: 700 }}><span>Total</span><span>Rs. {breakdown.total_amount}</span></div>
              </div>
            )}
          </div>
        </div>
      </form>
    </div>
  )
}
