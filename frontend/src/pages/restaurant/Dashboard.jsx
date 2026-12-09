import { useEffect, useState } from 'react'
import api from '../../services/api'

export default function RestaurantDashboard() {
  const [stats, setStats] = useState(null)
  const [thali, setThali] = useState(null)

  useEffect(() => {
    api.get('/api/restaurant-dashboard/stats').then((res) => setStats(res.data))
    api.get('/api/restaurant-dashboard/thali-summary').then((res) => setThali(res.data))
  }, [])

  if (!stats) return <div className="spinner-wrap">Loading...</div>

  return (
    <div>
      <div className="dash-header"><h2>Dashboard</h2></div>
      <div className="stat-grid">
        <div className="stat-card"><div className="label">Total Orders</div><div className="value">{stats.total_orders}</div></div>
        <div className="stat-card"><div className="label">Pending Orders</div><div className="value">{stats.pending_orders}</div></div>
        <div className="stat-card"><div className="label">Accepted / In Progress</div><div className="value">{stats.accepted_orders}</div></div>
        <div className="stat-card"><div className="label">Completed Orders</div><div className="value">{stats.completed_orders}</div></div>
        <div className="stat-card"><div className="label">Today's Sales</div><div className="value">Rs. {stats.today_sales}</div></div>
        <div className="stat-card"><div className="label">Monthly Sales</div><div className="value">Rs. {stats.monthly_sales}</div></div>
        <div className="stat-card"><div className="label">Average Order Value</div><div className="value">Rs. {Number(stats.average_order_value).toFixed(0)}</div></div>
      </div>

      {thali && (
        <>
          <h3>Steel Thali Circulation</h3>
          <div className="stat-grid">
            <div className="stat-card"><div className="label">Containers Issued</div><div className="value">{thali.containers_issued}</div></div>
            <div className="stat-card"><div className="label">Outstanding</div><div className="value">{thali.outstanding}</div></div>
            <div className="stat-card"><div className="label">Returns Requested</div><div className="value">{thali.returns_requested}</div></div>
            <div className="stat-card"><div className="label">Returns Verified</div><div className="value">{thali.returns_verified}</div></div>
            <div className="stat-card"><div className="label">Deposits Awaiting Refund</div><div className="value">Rs. {thali.deposits_awaiting_refund}</div></div>
          </div>
        </>
      )}
    </div>
  )
}
