import { Link } from 'react-router-dom'
import ImageWithFallback from './ImageWithFallback.jsx'

export default function RestaurantCard({ restaurant }) {
  return (
    <Link to={`/restaurants/${restaurant.id}`} className="restaurant-card">
      <div className="restaurant-card-img-wrap">
        <ImageWithFallback className="restaurant-card-img" src={restaurant.cover_image} alt={restaurant.name} />
        <span className={`badge restaurant-card-status ${restaurant.is_open ? 'badge-open' : 'badge-closed'}`}>
          {restaurant.is_open ? 'Open' : 'Closed'}
        </span>
        <span className="restaurant-card-rating">★ {Number(restaurant.rating).toFixed(1)}</span>
      </div>
      <div className="restaurant-card-body">
        <div className="restaurant-card-top">
          <h3>{restaurant.name}</h3>
          <span className="restaurant-card-time">{restaurant.prep_time_minutes} mins</span>
        </div>
        <span className="restaurant-card-cuisine">{restaurant.cuisine}</span>
        <p className="restaurant-desc">{restaurant.description}</p>
        <div className="flex-between">
          <span className="muted" style={{ fontSize: 12.5 }}>Min order Rs. {Number(restaurant.min_order_amount)}</span>
          <span className="btn btn-outline btn-sm">View Menu</span>
        </div>
      </div>
    </Link>
  )
}
