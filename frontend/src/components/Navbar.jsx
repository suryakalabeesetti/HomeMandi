import { useState } from 'react'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'
import { useCart } from '../context/CartContext.jsx'
import ConfirmModal from './ConfirmModal.jsx'

const LINKS = [
  { to: '/', label: 'Home' },
  { to: '/restaurants', label: 'Restaurants' },
  { to: '/offers', label: 'Offers' },
  { to: '/about', label: 'About' },
  { to: '/contact', label: 'Contact' },
]

export default function Navbar() {
  const { user, logout } = useAuth()
  const { itemCount } = useCart()
  const navigate = useNavigate()
  const [showLogoutConfirm, setShowLogoutConfirm] = useState(false)
  const [menuOpen, setMenuOpen] = useState(false)

  const handleLogoutConfirmed = () => {
    setShowLogoutConfirm(false)
    setMenuOpen(false)
    logout()
    navigate('/')
  }

  const closeMenu = () => setMenuOpen(false)

  return (
    <header className="navbar">
      <div className="navbar-inner">
        <Link to="/" className="navbar-logo" onClick={closeMenu}>
          <span className="logo-badge">🍛</span>
          Home Mandi
        </Link>
        <nav className="navbar-links">
          {LINKS.map((l) => (
            <NavLink key={l.to} to={l.to} end={l.to === '/'}>{l.label}</NavLink>
          ))}
          {user && <NavLink to="/orders">My Orders</NavLink>}
        </nav>
        <div className="navbar-links">
          <Link to="/cart" className="navbar-cart">
            🛒 Cart
            {itemCount > 0 && <span className="cart-badge">{itemCount}</span>}
          </Link>
          {user ? (
            <>
              <NavLink to="/profile">{user.full_name.split(' ')[0]}</NavLink>
              <button className="btn btn-ghost btn-sm" onClick={() => setShowLogoutConfirm(true)}>Logout</button>
            </>
          ) : (
            <Link to="/login" className="btn btn-primary btn-sm">Login</Link>
          )}
          <button
            className="navbar-toggle"
            aria-label={menuOpen ? 'Close menu' : 'Open menu'}
            aria-expanded={menuOpen}
            onClick={() => setMenuOpen((v) => !v)}
          >
            {menuOpen ? '✕' : '☰'}
          </button>
        </div>
      </div>

      {menuOpen && (
        <div className="navbar-mobile-panel">
          {LINKS.map((l) => (
            <NavLink key={l.to} to={l.to} end={l.to === '/'} onClick={closeMenu}>{l.label}</NavLink>
          ))}
          {user && <NavLink to="/orders" onClick={closeMenu}>My Orders</NavLink>}
          {user ? (
            <>
              <NavLink to="/profile" onClick={closeMenu}>{user.full_name.split(' ')[0]}'s Profile</NavLink>
              <button onClick={() => { closeMenu(); setShowLogoutConfirm(true) }}>Logout</button>
            </>
          ) : (
            <NavLink to="/login" onClick={closeMenu}>Login</NavLink>
          )}
        </div>
      )}

      {showLogoutConfirm && (
        <ConfirmModal
          title="Log out of Home Mandi?"
          message="You'll need to log in again to place orders or view your account."
          confirmLabel="Logout"
          onConfirm={handleLogoutConfirmed}
          onCancel={() => setShowLogoutConfirm(false)}
        />
      )}
    </header>
  )
}
