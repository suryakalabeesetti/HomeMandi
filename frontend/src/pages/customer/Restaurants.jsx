import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import api, { apiErrorMessage } from '../../services/api'
import RestaurantCard from '../../components/RestaurantCard.jsx'
import { LOCATIONS, toCityFilterValue } from '../../constants/locations.js'

const CUISINES = ['All', 'Yemeni & Arabic Mandi', 'Arabic Mandi & Grills', 'Mandi & Biryani', 'Mandi & Middle Eastern', 'Royal Mandi', 'Hyderabadi-Mandi Fusion', 'Mandi & Shawarma', 'Mandi & Seafood Grills', 'Mandi & Andhra Coastal', 'Mandi & Andhra Specials', 'Mandi & Konaseema Flavours']

const CITY_OPTIONS = ['All', ...Array.from(new Set(LOCATIONS.map(toCityFilterValue)))]

export default function Restaurants() {
  const [params, setParams] = useSearchParams()
  const [restaurants, setRestaurants] = useState([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState(params.get('search') || '')
  const [city, setCity] = useState(params.get('city') || 'All')
  const [cuisine, setCuisine] = useState('All')
  const [minRating, setMinRating] = useState(0)
  const [openOnly, setOpenOnly] = useState(false)
  const [sort, setSort] = useState('rating')
  const [error, setError] = useState(null)
  const [reloadKey, setReloadKey] = useState(0)

  useEffect(() => {
    setLoading(true)
    setError(null)
    api.get('/api/restaurants', {
      params: {
        search: search || undefined,
        city: city !== 'All' ? city : undefined,
        cuisine: cuisine !== 'All' ? cuisine : undefined,
        min_rating: minRating || undefined,
        open_only: openOnly || undefined,
        sort,
      },
    }).then((res) => setRestaurants(res.data))
      .catch((err) => setError(apiErrorMessage(err)))
      .finally(() => setLoading(false))
  }, [search, city, cuisine, minRating, openOnly, sort, reloadKey])

  return (
    <div className="container section">
      <div className="section-title" style={{ textAlign: 'left', marginBottom: 20 }}>
        <h2>All Restaurants</h2>
      </div>

      <div className="form-row mb-16">
        <input className="form-control" placeholder="Search restaurants or cuisines..." value={search}
          onChange={(e) => { setSearch(e.target.value); setParams({}) }} />
        <select className="form-control" value={city} onChange={(e) => { setCity(e.target.value); setParams({}) }}>
          {CITY_OPTIONS.map((c) => <option key={c} value={c}>{c === 'All' ? 'All Cities' : c}</option>)}
        </select>
        <select className="form-control" value={sort} onChange={(e) => setSort(e.target.value)}>
          <option value="rating">Sort: Rating</option>
          <option value="prep_time">Sort: Delivery Time</option>
        </select>
      </div>

      <div className="tag-row">
        {CUISINES.map((c) => (
          <button key={c} className={`chip ${cuisine === c ? 'active' : ''}`} onClick={() => setCuisine(c)}>{c}</button>
        ))}
      </div>
      <div className="tag-row">
        {[0, 4, 4.5].map((r) => (
          <button key={r} className={`chip ${minRating === r ? 'active' : ''}`} onClick={() => setMinRating(r)}>
            {r === 0 ? 'Any rating' : `${r}+ ★`}
          </button>
        ))}
        <button className={`chip ${openOnly ? 'active' : ''}`} onClick={() => setOpenOnly((v) => !v)}>Open now</button>
      </div>

      {loading ? (
        <div className="spinner-wrap">Loading restaurants... (the server may take a few seconds to wake up)</div>
      ) : error ? (
        <div className="empty-state">
          We couldn't reach Home Mandi's servers right now. {error}
          <div className="mt-16"><button className="btn btn-outline" onClick={() => setReloadKey((k) => k + 1)}>Retry</button></div>
        </div>
      ) : restaurants.length === 0 ? (
        <div className="empty-state">
          {city !== 'All' ? `Home Mandi isn't live in ${city} just yet - we're expanding soon!` : 'No restaurants match your filters.'}
        </div>
      ) : (
        <div className="grid">
          {restaurants.map((r) => <RestaurantCard key={r.id} restaurant={r} />)}
        </div>
      )}
    </div>
  )
}
