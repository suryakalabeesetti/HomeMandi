import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import api, { apiErrorMessage } from '../../services/api'
import MenuItemCard from '../../components/MenuItemCard.jsx'
import ImageWithFallback from '../../components/ImageWithFallback.jsx'
import { useCart } from '../../context/CartContext.jsx'

export default function RestaurantMenu() {
  const { id } = useParams()
  const [restaurant, setRestaurant] = useState(null)
  const [offers, setOffers] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [reloadKey, setReloadKey] = useState(0)
  const [activeCategory, setActiveCategory] = useState(null)
  const { itemCount } = useCart()

  useEffect(() => {
    setLoading(true)
    setError(null)
    api.get(`/api/restaurants/${id}`).then((res) => {
      setRestaurant(res.data)
      setActiveCategory(res.data.categories[0]?.id ?? null)
    }).catch((err) => setError(apiErrorMessage(err)))
      .finally(() => setLoading(false))
    api.get(`/api/restaurants/${id}/offers`).then((res) => setOffers(res.data)).catch(() => {})
  }, [id, reloadKey])

  if (loading) return <div className="spinner-wrap">Loading menu... (the server may take a few seconds to wake up)</div>
  if (error) return (
    <div className="empty-state">
      We couldn't reach Home Mandi's servers right now. {error}
      <div className="mt-16"><button className="btn btn-outline" onClick={() => setReloadKey((k) => k + 1)}>Retry</button></div>
    </div>
  )
  if (!restaurant) return <div className="empty-state">Restaurant not found.</div>

  const activeItems = restaurant.categories.find((c) => c.id === activeCategory)?.items || []

  return (
    <div>
      <div style={{ height: 230, position: 'relative' }}>
        <ImageWithFallback src={restaurant.cover_image} alt={restaurant.name} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
      </div>
      <div className="container" style={{ marginTop: -46 }}>
        <div className="card" style={{ marginBottom: 24 }}>
          <div className="flex-between">
            <div>
              <h2>{restaurant.name}</h2>
              <div className="restaurant-meta">
                <span className="rating">★ {Number(restaurant.rating).toFixed(1)}</span>
                <span>{restaurant.prep_time_minutes} mins</span>
                <span className="muted">{restaurant.cuisine}</span>
              </div>
            </div>
            <span className={`badge ${restaurant.is_open ? 'badge-open' : 'badge-closed'}`}>{restaurant.is_open ? 'Open' : 'Closed'}</span>
          </div>
          <p className="muted" style={{ marginTop: 10 }}>{restaurant.description}</p>
          <p className="muted" style={{ fontSize: 13 }}>{restaurant.address}, {restaurant.city} &middot; Min order Rs. {Number(restaurant.min_order_amount)}</p>
        </div>

        {!restaurant.is_open && (
          <div className="alert alert-info">This restaurant is currently closed and not accepting orders.</div>
        )}

        {offers.length > 0 && (
          <div className="tag-row mb-16">
            {offers.map((o) => (
              <span key={o.id} className="chip active" title={`Min order Rs. ${o.min_order_amount}`}>
                🏷 {o.title} - {o.discount_type === 'percent' ? `${o.discount_value}% off` : `Rs. ${o.discount_value} off`}
              </span>
            ))}
          </div>
        )}

        <div style={{ display: 'flex', gap: 24, alignItems: 'flex-start', flexWrap: 'wrap' }}>
          <div className="tag-row" style={{ flexDirection: 'column', minWidth: 170 }}>
            {restaurant.categories.map((c) => (
              <button key={c.id} className={`chip ${activeCategory === c.id ? 'active' : ''}`} style={{ width: '100%', textAlign: 'left' }}
                onClick={() => setActiveCategory(c.id)}>
                {c.name} ({c.items.length})
              </button>
            ))}
          </div>
          <div style={{ flex: 1, minWidth: 280, display: 'flex', flexDirection: 'column', gap: 14 }}>
            {activeItems.map((item) => (
              <MenuItemCard key={item.id} item={item} restaurant={restaurant} />
            ))}
          </div>
        </div>
      </div>

      {itemCount > 0 && (
        <div style={{ position: 'sticky', bottom: 0, background: '#fff', borderTop: '1px solid var(--border)', padding: '14px 0', marginTop: 30 }}>
          <div className="container flex-between">
            <span>{itemCount} item(s) in cart</span>
            <Link to="/cart" className="btn btn-primary">View Cart</Link>
          </div>
        </div>
      )}
    </div>
  )
}
