import { Link } from 'react-router-dom'

export default function Footer() {
  return (
    <footer>
      <div className="container">
        <div className="footer-grid">
          <div>
            <h4>Home Mandi</h4>
            <p style={{ fontSize: 13.5, color: '#cbb093' }}>Your favourite mandi, delivered with a royal experience - in reusable steel thalis.</p>
          </div>
          <div>
            <h4>Explore</h4>
            <Link to="/restaurants">Restaurants</Link>
            <Link to="/offers">Offers</Link>
            <Link to="/about">About Us</Link>
          </div>
          <div>
            <h4>Company</h4>
            <Link to="/contact">Contact</Link>
            <Link to="/about">Royal Dining - Smart Return</Link>
          </div>
          <div>
            <h4>Partner With Us</h4>
            <Link to="/restaurant/login">Restaurant Login</Link>
            <Link to="/admin/login">Admin Login</Link>
          </div>
        </div>
        <div className="footer-bottom">
          &copy; {new Date().getFullYear()} Home Mandi. All restaurant data shown is demo content for this prototype.
        </div>
      </div>
    </footer>
  )
}
