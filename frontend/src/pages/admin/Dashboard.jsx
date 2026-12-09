import { useEffect, useState } from 'react'
import api from '../../services/api'

export default function AdminDashboard() {
  const [overview, setOverview] = useState(null)

  useEffect(() => { api.get('/api/admin/overview').then((res) => setOverview(res.data)) }, [])

  if (!overview) return <div className="spinner-wrap">Loading...</div>

  const cards = [
    ['Total Customers', overview.total_customers],
    ['Total Restaurants', overview.total_restaurants],
    ['Active Restaurants', overview.active_restaurants],
    ['Pending Approvals', overview.pending_restaurant_approvals],
    ['Total Orders', overview.total_orders],
    ['Completed Orders', overview.completed_orders],
    ['Gross Order Value', `Rs. ${overview.gross_order_value}`],
    ['Platform Commission', `Rs. ${overview.platform_commission}`],
    ['Pending Refund Verifications', overview.pending_refunds],
    ['Outstanding Steel Thalis', overview.outstanding_steel_thalis],
  ]

  return (
    <div>
      <div className="dash-header"><h2>Platform Overview</h2></div>
      <div className="stat-grid">
        {cards.map(([label, value]) => (
          <div className="stat-card" key={label}><div className="label">{label}</div><div className="value">{value}</div></div>
        ))}
      </div>
    </div>
  )
}
