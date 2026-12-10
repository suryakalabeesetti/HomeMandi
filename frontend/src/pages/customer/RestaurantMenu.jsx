import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api, { apiErrorMessage } from '../../services/api'
import MenuItemCard from '../../components/MenuItemCard.jsx'
import ImageWithFallback from '../../components/ImageWithFallback.jsx'
import RestaurantMenuSkeleton from '../../components/RestaurantMenuSkeleton.jsx'
import { useCart } from '../../context/CartContext.jsx'
import { queryKeys } from '../../lib/queryClient.js'

export default function RestaurantMenu() {
  const { id } = useParams()
  const [activeCategory, setActiveCategory] = useState(null)
  const { itemCount } = useCart()

  // isLoading is only true while there is no cached data at all - revisiting a
  // recently-viewed restaurant renders instantly from cache while this refetches quietly
  // in the background (isFetching), never blocking or re-showing the skeleton.
  const {
    data: restaurant,
    isLoading,
    isError,
    error,
    refetch,
  } = useQuery({
    queryKey: queryKeys.restaurant(id),
    queryFn: async ({ signal }) => (await api.get(`/api/restaurants/${id}`, { signal })).data,
    staleTime: 60_000,
  })

  // Fetched independently and in parallel with the query above - a failure here (404,
  // timeout, etc.) is swallowed and never blocks or delays the restaurant/menu render.
  const { data: offers = [] } = useQuery({
    queryKey: queryKeys.restaurantOffers(id),
    queryFn: async ({ signal }) => (await api.get(`/api/restaurants/${id}/offers`, { signal })).data,
    staleTime: 60_000,
    retry: false,
    throwOnError: false,
  })

  // A different restaurant's previously-selected category id shouldn't carry over.
  useEffect(() => { setActiveCategory(null) }, [id])

  if (isLoading) return <RestaurantMenuSkeleton />
  if (isError) return (
    <div className="empty-state">
      We couldn't reach Home Mandi's servers right now. {apiErrorMessage(error)}
      <div className="mt-16"><button className="btn btn-outline" onClick={() => refetch()}>Retry</button></div>
    </div>
  )
  if (!restaurant) return <div className="empty-state">Restaurant not found.</div>

  const effectiveCategory = activeCategory ?? restaurant.categories[0]?.id ?? null
  const activeItems = restaurant.categories.find((c) => c.id === effectiveCategory)?.items || []

  return (
    <div className="restaurant-detail">
      <div className="restaurant-banner">
        <ImageWithFallback src={restaurant.cover_image} alt={restaurant.name} />
      </div>
      <div className="container">
        <div className="restaurant-header-card">
          <div className="restaurant-header-top">
            <h1 className="restaurant-name">{restaurant.name}</h1>
            <span className={`badge ${restaurant.is_open ? 'badge-open' : 'badge-closed'}`}>{restaurant.is_open ? 'Open Now' : 'Closed'}</span>
          </div>

          <div className="restaurant-meta-row">
            <span className="restaurant-meta-pill rating-pill">★ {Number(restaurant.rating).toFixed(1)}</span>
            <span className="restaurant-meta-pill">⏱ {restaurant.prep_time_minutes} mins</span>
            <span className="restaurant-meta-pill">{restaurant.cuisine}</span>
          </div>

          {restaurant.description && <p className="restaurant-description">{restaurant.description}</p>}

          <div className="restaurant-info-grid">
            <div className="restaurant-info-item">
              <span className="info-label">Address</span>
              <span className="info-value">{restaurant.address}, {restaurant.city}</span>
            </div>
            <div className="restaurant-info-item">
              <span className="info-label">Minimum Order</span>
              <span className="info-value">Rs. {Number(restaurant.min_order_amount)}</span>
            </div>
          </div>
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

        <div className="menu-layout">
          <aside className="menu-sidebar">
            {restaurant.categories.map((c) => (
              <button key={c.id} className={`chip menu-category-btn ${effectiveCategory === c.id ? 'active' : ''}`}
                onClick={() => setActiveCategory(c.id)}>
                {c.name} <span className="menu-category-count">{c.items.length}</span>
              </button>
            ))}
          </aside>
          <div className="menu-items">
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
