import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api, { apiErrorMessage } from '../../services/api'
import RestaurantCard from '../../components/RestaurantCard.jsx'
import RestaurantListSkeleton from '../../components/RestaurantListSkeleton.jsx'
import { LOCATIONS, toCityFilterValue } from '../../constants/locations.js'
import { queryKeys } from '../../lib/queryClient.js'

export default function Home() {
  const [search, setSearch] = useState('')
  const [location, setLocation] = useState(localStorage.getItem('hm_location') || 'Hyderabad')
  const navigate = useNavigate()

  useEffect(() => { localStorage.setItem('hm_location', location) }, [location])

  const city = toCityFilterValue(location)
  const {
    data: allRestaurants = [],
    isLoading,
    isError,
    error,
    refetch,
  } = useQuery({
    queryKey: queryKeys.restaurants({ city, sort: 'rating' }),
    queryFn: async ({ signal }) => (await api.get('/api/restaurants', { signal, params: { sort: 'rating', city } })).data,
    staleTime: 30_000,
  })
  const restaurants = allRestaurants.slice(0, 4)

  const handleSearch = (e) => {
    e.preventDefault()
    const params = new URLSearchParams()
    if (search) params.set('search', search)
    params.set('city', toCityFilterValue(location))
    navigate(`/restaurants?${params.toString()}`)
  }

  return (
    <div>
      <section className="hero">
        <div className="container">
          <div className="hero-location">
            📍
            <select value={location} onChange={(e) => setLocation(e.target.value)}>
              {LOCATIONS.map((loc) => (
                <option key={loc} value={loc}>{loc}</option>
              ))}
            </select>
          </div>
          <h1>Your Favourite Mandi, Delivered with a Royal Experience.</h1>
          <p>Discover authentic mandi, order from your favourite restaurants and enjoy sustainable dining with reusable steel thalis.</p>
          <form className="hero-search" onSubmit={handleSearch}>
            <input placeholder="Search restaurants, cuisines or dishes..." value={search} onChange={(e) => setSearch(e.target.value)} />
            <button type="submit">Search</button>
          </form>
          <div className="hero-actions mt-16">
            <button className="btn btn-primary" onClick={() => navigate(`/restaurants?city=${encodeURIComponent(toCityFilterValue(location))}`)}>Browse Restaurants</button>
            <button className="btn btn-outline" onClick={() => navigate('/about')}>How It Works</button>
          </div>
        </div>
      </section>

      <section className="section container">
        <div className="section-title">
          <h2>Featured Restaurants in {location}</h2>
          <p>Top-rated mandi houses loved by Home Mandi customers.</p>
        </div>
        {isLoading ? (
          <RestaurantListSkeleton count={4} />
        ) : isError ? (
          <div className="empty-state">
            We couldn't reach Home Mandi's servers right now. {apiErrorMessage(error)}
            <div className="mt-16"><button className="btn btn-outline" onClick={() => refetch()}>Retry</button></div>
          </div>
        ) : restaurants.length === 0 ? (
          <div className="empty-state">
            Home Mandi isn't live in {location} just yet - we're expanding soon! Meanwhile, explore our Hyderabad restaurants.
            <div className="mt-16"><button className="btn btn-outline" onClick={() => setLocation('Hyderabad')}>Switch to Hyderabad</button></div>
          </div>
        ) : (
          <div className="grid">
            {restaurants.map((r) => <RestaurantCard key={r.id} restaurant={r} />)}
          </div>
        )}
        <div className="text-center mt-16">
          <button className="btn btn-outline" onClick={() => navigate('/restaurants')}>View All Restaurants</button>
        </div>
      </section>

      <section className="section" style={{ background: '#fff' }}>
        <div className="container">
          <div className="section-title">
            <h2>How Home Mandi Works</h2>
          </div>
          <div className="grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
            {[
              ['1. Browse', 'Pick from our curated mandi restaurants near you.'],
              ['2. Order', 'Customize your mandi, add sides and apply offers.'],
              ['3. Royal Dining', 'Your food arrives in a reusable steel thali.'],
              ['4. Smart Return', 'Request a pickup and get your deposit refunded.'],
            ].map(([title, desc]) => (
              <div className="card text-center" key={title}>
                <h4>{title}</h4>
                <p className="muted" style={{ fontSize: 13.5 }}>{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="section">
        <div className="container">
          <div className="thali-box" style={{ display: 'flex', gap: 24, flexWrap: 'wrap', alignItems: 'center' }}>
            <div style={{ flex: 2, minWidth: 260 }}>
              <h2>Royal Dining - Smart Return</h2>
              <p className="muted">
                Home Mandi serves every order in premium reusable steel thalis instead of disposable packaging.
                Pay a small refundable deposit, enjoy your meal, and get it refunded once the thali is returned and verified.
              </p>
            </div>
            <button className="btn btn-primary" onClick={() => navigate('/about')}>Learn More</button>
          </div>
        </div>
      </section>
    </div>
  )
}
