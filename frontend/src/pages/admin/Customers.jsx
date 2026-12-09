import { useEffect, useState } from 'react'
import api from '../../services/api'

export default function AdminCustomers() {
  const [customers, setCustomers] = useState([])

  const load = () => api.get('/api/admin/customers').then((res) => setCustomers(res.data))
  useEffect(() => { load() }, [])

  const toggle = async (c) => {
    await api.post(`/api/admin/customers/${c.id}/${c.is_active ? 'deactivate' : 'activate'}`)
    load()
  }

  return (
    <div>
      <div className="dash-header"><h2>Customers</h2></div>
      <div className="table-wrap">
        <table>
          <thead><tr><th>Name</th><th>Email</th><th>Phone</th><th>Total Orders</th><th>Status</th><th></th></tr></thead>
          <tbody>
            {customers.map((c) => (
              <tr key={c.id}>
                <td>{c.full_name}</td>
                <td>{c.email}</td>
                <td>{c.phone}</td>
                <td>{c.total_orders}</td>
                <td><span className={`badge ${c.is_active ? 'badge-open' : 'badge-closed'}`}>{c.is_active ? 'Active' : 'Deactivated'}</span></td>
                <td><button className="btn btn-outline btn-sm" onClick={() => toggle(c)}>{c.is_active ? 'Deactivate' : 'Activate'}</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
