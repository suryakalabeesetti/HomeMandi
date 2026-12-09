import { useState } from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'
import ConfirmModal from '../components/ConfirmModal.jsx'

const LINKS = [
  { to: '/admin/dashboard', label: 'Dashboard' },
  { to: '/admin/restaurants', label: 'Restaurants' },
  { to: '/admin/customers', label: 'Customers' },
  { to: '/admin/orders', label: 'Orders' },
  { to: '/admin/payments', label: 'Payments' },
  { to: '/admin/returns', label: 'Steel Thali Returns' },
  { to: '/admin/coupons', label: 'Coupons' },
  { to: '/admin/support', label: 'Support' },
  { to: '/admin/audit-log', label: 'Audit Log' },
  { to: '/admin/settings', label: 'Settings' },
]

export default function AdminLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [showLogoutConfirm, setShowLogoutConfirm] = useState(false)

  const handleLogoutConfirmed = () => {
    setShowLogoutConfirm(false)
    logout()
    navigate('/admin/login')
  }

  return (
    <div className="dash-layout">
      <aside className="dash-sidebar">
        <span className="brand">🍛 Home Mandi Admin</span>
        <nav>
          {LINKS.map((l) => (
            <NavLink key={l.to} to={l.to} className={({ isActive }) => (isActive ? 'active' : '')}>
              {l.label}
            </NavLink>
          ))}
          <button onClick={() => setShowLogoutConfirm(true)}>Logout ({user?.full_name?.split(' ')[0]})</button>
        </nav>
      </aside>
      <main className="dash-main">
        <Outlet />
      </main>

      {showLogoutConfirm && (
        <ConfirmModal
          title="Log out of the admin dashboard?"
          message="You'll need to log in again to manage restaurants, orders or platform settings."
          confirmLabel="Logout"
          onConfirm={handleLogoutConfirmed}
          onCancel={() => setShowLogoutConfirm(false)}
        />
      )}
    </div>
  )
}
