import { useSearchParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api, { apiErrorMessage } from '../../services/api'
import RestaurantCard from '../../components/RestaurantCard.jsx'
import RestaurantListSkeleton from '../../components/RestaurantListSkeleton.jsx'
import { LOCATIONS, toCityFilterValue } from '../../constants/locations.js'
import { queryKeys } from '../../lib/queryClient.js'

const CUISINES = ['All', 'Yemeni & Arabic Mandi', 'Arabic Mandi & Grills', 'Mandi & Biryani', 'Mandi & Middle Eastern', 'Royal Mandi', 'Hyderabadi-Mandi Fusion', 'Mandi & Shawarma', 'Mandi & Seafood Grills', 'Mandi & Andhra Coastal', 'Mandi & Andhra Specials', 'Mandi & Konaseema Flavours']

const CITY_OPTIONS = ['All', ...Array.from(new Set(LOCATIONS.map(toCityFilterValue)))]

// All filters live in the URL (not component state) so the back/forward button, and
// navigating away to a restaurant and back, restores exactly what was selected - React
// Router keeps search params across that round trip for free.
export default function Restaurants() {
  const [params, setParams] = useSearchParams()

  const search = params.get('search') || ''
  const city = params.get('city') || 'All'
  const cuisine = params.get('cuisine') || 'All'
  const minRating = Number(params.get('min_rating') || 0)
  const openOnly = params.get('open_only') === '1'
  const sort = params.get('sort') || 'rating'

  const setFilter = (key, value) => {
    const next = new URLSearchParams(params)
    if (value === '' || value === 'All' || value === 0 || value === false) next.delete(key)
    else next.set(key, value === true ? '1' : String(value))
    setParams(next, { replace: true })
  }

  const filters = { search, city, cuisine, minRating, openOnly, sort }

  const {
    data: restaurants = [],
    isLoading,
    isError,
    error,
    refetch,
  } = useQuery({
    queryKey: queryKeys.restaurants(filters),
    queryFn: async ({ signal }) => (await api.get('/api/restaurants', {
      signal,
      params: {
        search: search || undefined,
        city: city !== 'All' ? city : undefined,
        cuisine: cuisine !== 'All' ? cuisine : undefined,
        min_rating: minRating || undefined,
        open_only: openOnly || undefined,
        sort,
      },
    })).data,
    staleTime: 30_000,
  })

  return (
    <div className="container section">
      <div className="section-title" style={{ textAlign: 'left', marginBottom: 20 }}>
        <h2>All Restaurants</h2>
      </div>

      <div className="form-row mb-16">
        <input className="form-control" placeholder="Search restaurants or cuisines..." value={search}
          onChange={(e) => setFilter('search', e.target.value)} />
        <select className="form-control" value={city} onChange={(e) => setFilter('city', e.target.value)}>
          {CITY_OPTIONS.map((c) => <option key={c} value={c}>{c === 'All' ? 'All Cities' : c}</option>)}
        </select>
        <select className="form-control" value={sort} onChange={(e) => setFilter('sort', e.target.value)}>
          <option value="rating">Sort: Rating</option>
          <option value="prep_time">Sort: Delivery Time</option>
        </select>
      </div>

      <div className="tag-row">
        {CUISINES.map((c) => (
          <button key={c} className={`chip ${cuisine === c ? 'active' : ''}`} onClick={() => setFilter('cuisine', c)}>{c}</button>
        ))}
      </div>
      <div className="tag-row">
        {[0, 4, 4.5].map((r) => (
          <button key={r} className={`chip ${minRating === r ? 'active' : ''}`} onClick={() => setFilter('min_rating', r)}>
            {r === 0 ? 'Any rating' : `${r}+ ★`}
          </button>
        ))}
        <button className={`chip ${openOnly ? 'active' : ''}`} onClick={() => setFilter('open_only', !openOnly)}>Open now</button>
      </div>

      {isLoading ? (
        <RestaurantListSkeleton />
      ) : isError ? (
        <div className="empty-state">
          We couldn't reach Home Mandi's servers right now. {apiErrorMessage(error)}
          <div className="mt-16"><button className="btn btn-outline" onClick={() => refetch()}>Retry</button></div>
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
