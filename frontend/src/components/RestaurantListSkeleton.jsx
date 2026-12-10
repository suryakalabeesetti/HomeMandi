import './Skeletons.css'

export default function RestaurantListSkeleton({ count = 6 }) {
  return (
    <div className="grid">
      {Array.from({ length: count }).map((_, i) => (
        <div className="restaurant-card" key={i}>
          <div className="restaurant-card-img-wrap">
            <div className="skeleton-shimmer" style={{ width: '100%', height: 180 }} />
          </div>
          <div className="restaurant-card-body">
            <div className="skeleton-bar skeleton-shimmer" style={{ width: '65%', height: 18 }} />
            <div className="skeleton-bar skeleton-shimmer" style={{ width: '40%', height: 12 }} />
            <div className="skeleton-bar skeleton-shimmer" style={{ width: '90%', height: 12 }} />
            <div className="skeleton-bar skeleton-shimmer" style={{ width: '50%', height: 12 }} />
          </div>
        </div>
      ))}
    </div>
  )
}
