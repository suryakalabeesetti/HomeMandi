import { useState } from 'react'
import api, { apiErrorMessage } from '../../services/api'

const FAQS = [
  ['How does the steel thali deposit work?', 'You pay a small refundable deposit per thali at checkout. Request a return from your account once you are done, and the verified deposit is refunded.'],
  ['Can I order from multiple restaurants at once?', 'No - each Home Mandi order is placed with a single restaurant so your food arrives together and fresh.'],
  ['Is online payment real?', 'This demo uses a simulated payment provider. No real money is transferred.'],
  ['How do I cancel an order?', 'You can cancel from the Order Details page while your order is still Pending or Accepted.'],
]

export default function Contact() {
  const [form, setForm] = useState({ name: '', email: '', subject: '', message: '' })
  const [sent, setSent] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await api.post('/api/support', form)
      setSent(true)
    } catch (e2) {
      setError(apiErrorMessage(e2))
    }
  }

  return (
    <div className="container section">
      <h2>Contact & Support</h2>
      <div style={{ display: 'flex', gap: 30, flexWrap: 'wrap' }}>
        <div className="card" style={{ flex: 1, minWidth: 300 }}>
          <h4>Send us a message</h4>
          {sent ? (
            <div className="alert alert-success">Thanks! Our support team will get back to you shortly.</div>
          ) : (
            <form onSubmit={handleSubmit}>
              <div className="form-group"><label>Name</label><input required className="form-control" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></div>
              <div className="form-group"><label>Email</label><input required type="email" className="form-control" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} /></div>
              <div className="form-group"><label>Subject</label><input required className="form-control" value={form.subject} onChange={(e) => setForm({ ...form, subject: e.target.value })} /></div>
              <div className="form-group"><label>Message</label><textarea required className="form-control" rows={4} value={form.message} onChange={(e) => setForm({ ...form, message: e.target.value })} /></div>
              {error && <div className="alert alert-error">{error}</div>}
              <button className="btn btn-primary">Send Message</button>
            </form>
          )}
        </div>
        <div style={{ flex: 1, minWidth: 300 }}>
          <h4>Frequently Asked Questions</h4>
          {FAQS.map(([q, a]) => (
            <div className="card mb-16" key={q}>
              <strong>{q}</strong>
              <p className="muted" style={{ fontSize: 13.5, marginTop: 6 }}>{a}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
