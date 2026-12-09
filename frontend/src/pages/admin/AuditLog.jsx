import { useEffect, useState } from 'react'
import api from '../../services/api'

export default function AdminAuditLog() {
  const [logs, setLogs] = useState([])

  useEffect(() => { api.get('/api/admin/audit-log').then((res) => setLogs(res.data)) }, [])

  return (
    <div>
      <div className="dash-header"><h2>Admin Audit Log</h2></div>
      <p style={{ color: 'var(--ink-soft)' }}>Every approval, rejection, suspension, support response and announcement is recorded here for accountability.</p>
      <div className="table-wrap">
        <table>
          <thead><tr><th>When</th><th>Admin</th><th>Action</th><th>Target</th><th>Details</th></tr></thead>
          <tbody>
            {logs.map((l) => (
              <tr key={l.id}>
                <td>{new Date(l.created_at).toLocaleString()}</td>
                <td>{l.admin_name || `User #${l.admin_user_id}`}</td>
                <td><span className="chip">{l.action}</span></td>
                <td>{l.target_type ? `${l.target_type} #${l.target_id}` : '-'}</td>
                <td>{l.details || '-'}</td>
              </tr>
            ))}
            {logs.length === 0 && <tr><td colSpan={5}>No audit entries yet.</td></tr>}
          </tbody>
        </table>
      </div>
    </div>
  )
}
