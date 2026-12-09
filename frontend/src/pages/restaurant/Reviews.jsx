import { useEffect, useState } from 'react'
import api from '../../services/api'

export default function RestaurantReviews() {
  const [reviews, setReviews] = useState([])
  const [replyFor, setReplyFor] = useState(null)
  const [replyText, setReplyText] = useState('')

  const load = () => api.get('/api/restaurant-dashboard/reviews').then((res) => setReviews(res.data))
  useEffect(() => { load() }, [])

  const submitReply = async (review) => {
    await api.post(`/api/restaurant-dashboard/reviews/${review.id}/respond`, { owner_response: replyText })
    setReplyFor(null)
    setReplyText('')
    load()
  }

  return (
    <div>
      <div className="dash-header"><h2>Customer Reviews</h2></div>
      <p style={{ color: 'var(--ink-soft)' }}>Only customers with a verified, delivered order can leave a review. You can reply publicly, but you can never edit or remove a customer's rating or comment.</p>

      {reviews.map((r) => (
        <div key={r.id} className="card mb-16">
          <div className="flex-between">
            <div>
              <strong>{r.customer_name || 'Customer'}</strong>
              <span style={{ marginLeft: 10, color: 'var(--accent)' }}>{'★'.repeat(r.rating)}{'☆'.repeat(5 - r.rating)}</span>
            </div>
            <span style={{ color: 'var(--ink-soft)', fontSize: 13 }}>Order #{r.order_id} · {new Date(r.created_at).toLocaleDateString()}</span>
          </div>
          {r.comment && <p className="mt-16">{r.comment}</p>}

          {r.owner_response ? (
            <div className="alert alert-info mt-16">
              <strong>Your response:</strong> {r.owner_response}
            </div>
          ) : replyFor === r.id ? (
            <div className="mt-16">
              <textarea className="form-control" rows={2} value={replyText} onChange={(e) => setReplyText(e.target.value)} placeholder="Write a public response..." />
              <div className="flex-between mt-16">
                <button className="btn btn-ghost btn-sm" onClick={() => setReplyFor(null)}>Cancel</button>
                <button className="btn btn-primary btn-sm" onClick={() => submitReply(r)}>Post Response</button>
              </div>
            </div>
          ) : (
            <button className="btn btn-outline btn-sm mt-16" onClick={() => { setReplyFor(r.id); setReplyText('') }}>Reply</button>
          )}
        </div>
      ))}
      {reviews.length === 0 && <div className="card">No reviews yet.</div>}
    </div>
  )
}
