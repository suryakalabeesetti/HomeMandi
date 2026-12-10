import { Link } from 'react-router-dom'
import ImageWithFallback from './ImageWithFallback.jsx'

export default function RestaurantCard({ restaurant }) {
  return (
    <Link to={`/restaurants/${restaurant.id}`} className="restaurant-card">
      <ImageWithFallback className="restaurant-card-img" src={restaurant.cover_image} alt={restaurant.name} />
      <div className="restaurant-card-body">
        <div className="restaurant-card-top">
          <h3>{restaurant.name}</h3>
          <span className={`badge ${restaurant.is_open ? 'badge-open' : 'badge-closed'}`}>
            {restaurant.is_open ? 'Open' : 'Closed'}
          </span>
        </div>
        <div className="restaurant-meta">
          <span className="rating">★ {Number(restaurant.rating).toFixed(1)}</span>
          <span>{restaurant.prep_time_minutes} mins</span>
          <span className="muted">{restaurant.cuisine}</span>
        </div>
        <p className="restaurant-desc">{restaurant.description}</p>
        <div className="flex-between">
          <span className="muted" style={{ fontSize: 12.5 }}>Min order Rs. {Number(restaurant.min_order_amount)}</span>
          <span className="btn btn-outline btn-sm">View Menu</span>
        </div>
      </div>
    </Link>
  )
}
