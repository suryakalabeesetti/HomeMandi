import './Skeletons.css'

export default function RestaurantMenuSkeleton() {
  return (
    <div className="restaurant-detail">
      <div className="restaurant-banner skeleton-shimmer" />
      <div className="container">
        <div className="restaurant-header-card">
          <div className="restaurant-header-top">
            <div className="skeleton-bar skeleton-shimmer" style={{ width: 220, height: 28 }} />
            <div className="skeleton-pill skeleton-shimmer" style={{ width: 90 }} />
          </div>
          <div className="restaurant-meta-row">
            {[64, 88, 104].map((w, i) => (
              <div key={i} className="skeleton-pill skeleton-shimmer" style={{ width: w }} />
            ))}
          </div>
          <div className="restaurant-info-grid">
            <div className="skeleton-bar skeleton-shimmer" style={{ width: '75%', height: 34 }} />
            <div className="skeleton-bar skeleton-shimmer" style={{ width: '60%', height: 34 }} />
          </div>
        </div>

        <div className="menu-layout">
          <aside className="menu-sidebar">
            {Array.from({ length: 5 }).map((_, i) => (
              <div key={i} className="skeleton-bar skeleton-shimmer" style={{ height: 34, borderRadius: 10 }} />
            ))}
          </aside>
          <div className="menu-items">
            {Array.from({ length: 4 }).map((_, i) => (
              <div key={i} className="food-card">
                <div className="food-card-img skeleton-shimmer" />
                <div className="food-card-body">
                  <div className="skeleton-bar skeleton-shimmer" style={{ width: '55%', height: 16, marginBottom: 10 }} />
                  <div className="skeleton-bar skeleton-shimmer" style={{ width: '92%', height: 12, marginBottom: 6 }} />
                  <div className="skeleton-bar skeleton-shimmer" style={{ width: '40%', height: 12, marginBottom: 14 }} />
                  <div className="skeleton-bar skeleton-shimmer" style={{ width: 72, height: 28 }} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
