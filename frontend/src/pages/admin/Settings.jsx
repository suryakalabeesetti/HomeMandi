import { useEffect, useState } from 'react'
import api, { apiErrorMessage } from '../../services/api'

export default function AdminSettings() {
  const [settings, setSettings] = useState([])
  const [edits, setEdits] = useState({})
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  const load = () => api.get('/api/admin/settings').then((res) => setSettings(res.data))
  useEffect(() => { load() }, [])

  const handleSave = async (key) => {
    setMessage(''); setError('')
    try {
      await api.put(`/api/admin/settings/${key}`, { value: edits[key] })
      setMessage(`${key} updated.`)
      load()
    } catch (e) {
      setError(apiErrorMessage(e))
    }
  }

  return (
    <div>
      <div className="dash-header"><h2>Platform Settings</h2></div>
      <p className="muted mb-16">These values apply platform-wide and are used for every new order's pricing calculation.</p>
      {message && <div className="alert alert-success">{message}</div>}
      {error && <div className="alert alert-error">{error}</div>}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 14, maxWidth: 560 }}>
        {settings.map((s) => (
          <div className="card" key={s.key}>
            <label style={{ fontWeight: 700 }}>{s.key.replace(/_/g, ' ')}</label>
            <p className="muted" style={{ fontSize: 12.5 }}>{s.description}</p>
            <div style={{ display: 'flex', gap: 8 }}>
              <input className="form-control" defaultValue={s.value} onChange={(e) => setEdits({ ...edits, [s.key]: e.target.value })} />
              <button className="btn btn-outline" onClick={() => handleSave(s.key)}>Save</button>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
