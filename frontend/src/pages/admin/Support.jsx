import { useEffect, useState } from 'react'
import api from '../../services/api'

export default function AdminSupport() {
  const [tickets, setTickets] = useState([])
  const [filter, setFilter] = useState('')
  const [replyFor, setReplyFor] = useState(null)
  const [replyText, setReplyText] = useState('')

  const load = () => api.get('/api/admin/support', { params: filter ? { status_filter: filter } : {} }).then((res) => setTickets(res.data))
  useEffect(() => { load() }, [filter])

  const submitReply = async (ticket) => {
    await api.post(`/api/admin/support/${ticket.id}/respond`, { admin_response: replyText, status: 'resolved' })
    setReplyFor(null)
    setReplyText('')
    load()
  }

  return (
    <div>
      <div className="dash-header">
        <h2>Support Tickets</h2>
        <select className="form-control" style={{ width: 180 }} value={filter} onChange={(e) => setFilter(e.target.value)}>
          <option value="">All statuses</option>
          <option value="open">Open</option>
          <option value="in_progress">In Progress</option>
          <option value="resolved">Resolved</option>
          <option value="closed">Closed</option>
        </select>
      </div>

      {tickets.map((t) => (
        <div key={t.id} className="card mb-16">
          <div className="flex-between">
            <div>
              <strong>{t.subject}</strong>
              {t.category && <span className="chip" style={{ marginLeft: 10 }}>{t.category}</span>}
              {t.restaurant_id && <span className="chip" style={{ marginLeft: 6 }}>Restaurant #{t.restaurant_id}</span>}
            </div>
            <span className={`badge ${t.status === 'resolved' || t.status === 'closed' ? 'badge-open' : 'badge-neutral'}`}>{t.status}</span>
          </div>
          <p style={{ color: 'var(--ink-soft)', fontSize: 13 }}>{t.name} ({t.email}) {t.order_id ? `· Order #${t.order_id}` : ''}</p>
          <p>{t.message}</p>

          {t.admin_response ? (
            <div className="alert alert-info"><strong>Response:</strong> {t.admin_response}</div>
          ) : replyFor === t.id ? (
            <div>
              <textarea className="form-control" rows={2} value={replyText} onChange={(e) => setReplyText(e.target.value)} />
              <div className="flex-between mt-16">
                <button className="btn btn-ghost btn-sm" onClick={() => setReplyFor(null)}>Cancel</button>
                <button className="btn btn-primary btn-sm" onClick={() => submitReply(t)}>Send Response</button>
              </div>
            </div>
          ) : (
            <button className="btn btn-outline btn-sm" onClick={() => { setReplyFor(t.id); setReplyText('') }}>Respond</button>
          )}
        </div>
      ))}
      {tickets.length === 0 && <div className="card">No support tickets.</div>}
    </div>
  )
}
