import { useEffect, useState } from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'
import api from '../services/api'
import ConfirmModal from '../components/ConfirmModal.jsx'

const LINKS = [
  { to: '/restaurant/dashboard', label: 'Dashboard' },
  { to: '/restaurant/orders', label: 'Orders' },
  { to: '/restaurant/menu', label: 'Menu' },
  { to: '/restaurant/offers', label: 'Offers' },
  { to: '/restaurant/reviews', label: 'Reviews' },
  { to: '/restaurant/earnings', label: 'Earnings' },
  { to: '/restaurant/returns', label: 'Thali Returns' },
  { to: '/restaurant/profile', label: 'Profile' },
]

export default function RestaurantLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [showLogoutConfirm, setShowLogoutConfirm] = useState(false)
  const [checking, setChecking] = useState(true)

  useEffect(() => {
    let cancelled = false
    api.get('/api/restaurant-applications/status').then((res) => {
      if (cancelled) return
      const r = res.data
      if (r.status !== 'approved' || !r.onboarding_completed) {
        navigate('/restaurant/application-status', { replace: true })
      } else {
        setChecking(false)
      }
    }).catch(() => { if (!cancelled) setChecking(false) })
    return () => { cancelled = true }
  }, [navigate])

  const handleLogoutConfirmed = () => {
    setShowLogoutConfirm(false)
    logout()
    navigate('/restaurant/login')
  }

  if (checking) return <div className="spinner-wrap">Loading...</div>

  return (
    <div className="dash-layout">
      <aside className="dash-sidebar">
        <span className="brand">🍛 Home Mandi</span>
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
          title="Log out of your restaurant dashboard?"
          message="You'll need to log in again to manage orders, menu or earnings."
          confirmLabel="Logout"
          onConfirm={handleLogoutConfirmed}
          onCancel={() => setShowLogoutConfirm(false)}
        />
      )}
    </div>
  )
}
