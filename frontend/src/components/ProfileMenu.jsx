import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'

export default function ProfileMenu({ user, onLogoutClick }) {
  const [open, setOpen] = useState(false)
  const wrapRef = useRef(null)

  useEffect(() => {
    if (!open) return
    const handleOutside = (e) => {
      if (wrapRef.current && !wrapRef.current.contains(e.target)) {
        setOpen(false)
      }
    }
    document.addEventListener('mousedown', handleOutside)
    document.addEventListener('touchstart', handleOutside)
    return () => {
      document.removeEventListener('mousedown', handleOutside)
      document.removeEventListener('touchstart', handleOutside)
    }
  }, [open])

  const initial = user.full_name?.trim()?.[0]?.toUpperCase() || '?'

  const closeThen = (fn) => () => {
    setOpen(false)
    fn?.()
  }

  return (
    <div className="profile-menu-wrap" ref={wrapRef}>
      <button
        type="button"
        className="profile-avatar"
        onClick={() => setOpen((v) => !v)}
        aria-haspopup="true"
        aria-expanded={open}
        aria-label={`${user.full_name}'s account menu`}
      >
        {initial}
      </button>
      {open && (
        <div className="profile-dropdown" role="menu">
          <div className="profile-dropdown-name">{user.full_name}</div>
          <Link to="/profile" role="menuitem" onClick={closeThen()}>My Profile</Link>
          <Link to="/orders" role="menuitem" onClick={closeThen()}>My Orders</Link>
          <Link to="/addresses" role="menuitem" onClick={closeThen()}>Manage Addresses</Link>
          <button type="button" className="danger" role="menuitem" onClick={closeThen(onLogoutClick)}>Logout</button>
        </div>
      )}
    </div>
  )
}
