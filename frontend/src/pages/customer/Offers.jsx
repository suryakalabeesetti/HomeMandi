import { useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api from '../../services/api'
import { queryKeys } from '../../lib/queryClient.js'

export default function Offers() {
  const navigate = useNavigate()
  const { data: coupons = [] } = useQuery({
    queryKey: queryKeys.coupons(),
    queryFn: async ({ signal }) => (await api.get('/api/coupons/active', { signal })).data,
    staleTime: 30_000,
  })

  return (
    <div className="container section">
      <div className="section-title">
        <h2>Offers & Promotions</h2>
        <p>Apply these codes at checkout to save on your order.</p>
      </div>
      <div className="grid">
        {coupons.map((c) => (
          <div key={c.id} className="card">
            <div className="flex-between">
              <h3 style={{ color: 'var(--orange-dark)' }}>{c.code}</h3>
              <span className="badge badge-neutral">{c.discount_type === 'percent' ? `${c.discount_value}% OFF` : `Rs. ${c.discount_value} OFF`}</span>
            </div>
            <p className="muted" style={{ fontSize: 13.5 }}>Minimum order Rs. {c.min_order_amount}{c.max_discount_amount ? ` - max discount Rs. ${c.max_discount_amount}` : ''}</p>
            <button className="btn btn-outline btn-sm" onClick={() => navigate('/restaurants')}>Order Now</button>
          </div>
        ))}
        {coupons.length === 0 && <div className="empty-state">No active offers right now. Check back soon!</div>}
      </div>
    </div>
  )
}
