import { useEffect, useState } from 'react'
import api, { apiErrorMessage } from '../../services/api'
import { queryClient } from '../../lib/queryClient.js'

const BLANK_ITEM = { category_id: '', name: '', description: '', image: '', price: '', is_veg: true, is_available: true, serving_size: 'Regular (serves 1)', customization_options: '', prep_time_minutes: '' }

export default function RestaurantMenuManage() {
  const [categories, setCategories] = useState([])
  const [items, setItems] = useState([])
  const [newCategory, setNewCategory] = useState('')
  const [editingCategory, setEditingCategory] = useState(null)
  const [editing, setEditing] = useState(null)
  const [form, setForm] = useState(BLANK_ITEM)
  const [error, setError] = useState('')
  const [historyFor, setHistoryFor] = useState(null)
  const [history, setHistory] = useState([])

  const load = () => {
    api.get('/api/restaurant-dashboard/menu/categories').then((res) => setCategories(res.data))
    api.get('/api/restaurant-dashboard/menu/items').then((res) => setItems(res.data))
    // The customer-facing menu/listing cache doesn't know this restaurant's public id from
    // here, so invalidate broadly by key prefix - correct and cheap, since only an owner's
    // own tab is ever affected.
    queryClient.invalidateQueries({ queryKey: ['restaurant'] })
    queryClient.invalidateQueries({ queryKey: ['restaurants'] })
  }
  useEffect(() => { load() }, [])

  const handleAddCategory = async (e) => {
    e.preventDefault()
    if (!newCategory.trim()) return
    await api.post('/api/restaurant-dashboard/menu/categories', { name: newCategory, sort_order: categories.length })
    setNewCategory('')
    load()
  }

  const handleRenameCategory = async (id, name) => {
    await api.put(`/api/restaurant-dashboard/menu/categories/${id}`, { name })
    setEditingCategory(null)
    load()
  }

  const handleToggleCategoryActive = async (c) => {
    await api.put(`/api/restaurant-dashboard/menu/categories/${c.id}`, { is_active: !c.is_active })
    load()
  }

  const handleDeleteCategory = async (id) => {
    if (!confirm('Delete this category? Items in it become uncategorised.')) return
    await api.delete(`/api/restaurant-dashboard/menu/categories/${id}`)
    load()
  }

  const startNewItem = () => { setEditing('new'); setForm(BLANK_ITEM) }
  const startEditItem = (item) => { setEditing(item.id); setForm({ ...item, category_id: item.category_id || '', prep_time_minutes: item.prep_time_minutes || '' }) }

  const handleSubmitItem = async (e) => {
    e.preventDefault()
    setError('')
    try {
      const payload = {
        ...form,
        category_id: form.category_id || null,
        price: Number(form.price),
        prep_time_minutes: form.prep_time_minutes ? Number(form.prep_time_minutes) : null,
      }
      if (editing === 'new') await api.post('/api/restaurant-dashboard/menu/items', payload)
      else await api.put(`/api/restaurant-dashboard/menu/items/${editing}`, payload)
      setEditing(null)
      load()
    } catch (e2) {
      setError(apiErrorMessage(e2))
    }
  }

  const handleDelete = async (id) => {
    if (!confirm('Delete this menu item?')) return
    await api.delete(`/api/restaurant-dashboard/menu/items/${id}`)
    load()
  }

  const toggleAvailability = async (item) => {
    await api.put(`/api/restaurant-dashboard/menu/items/${item.id}`, { is_available: !item.is_available })
    load()
  }

  const viewHistory = async (item) => {
    setHistoryFor(item)
    const { data } = await api.get(`/api/restaurant-dashboard/menu/items/${item.id}/price-history`)
    setHistory(data)
  }

  return (
    <div>
      <div className="dash-header"><h2>Menu Management</h2></div>

      <div className="card mb-16">
        <h4>Categories</h4>
        <div className="tag-row">
          {categories.map((c) => (
            <span key={c.id} className="chip" style={{ display: 'flex', alignItems: 'center', gap: 6, opacity: c.is_active ? 1 : 0.5 }}>
              {editingCategory === c.id ? (
                <input
                  autoFocus
                  defaultValue={c.name}
                  style={{ width: 120 }}
                  onBlur={(e) => handleRenameCategory(c.id, e.target.value)}
                  onKeyDown={(e) => { if (e.key === 'Enter') handleRenameCategory(c.id, e.target.value) }}
                />
              ) : (
                <span onClick={() => setEditingCategory(c.id)} style={{ cursor: 'pointer' }}>{c.name}</span>
              )}
              <button className="btn btn-ghost btn-sm" style={{ padding: '0 4px' }} onClick={() => handleToggleCategoryActive(c)} title={c.is_active ? 'Hide category' : 'Show category'}>
                {c.is_active ? '👁' : '🚫'}
              </button>
              <button className="btn btn-ghost btn-sm" style={{ padding: '0 4px' }} onClick={() => handleDeleteCategory(c.id)} title="Delete category">✕</button>
            </span>
          ))}
        </div>
        <form onSubmit={handleAddCategory} style={{ display: 'flex', gap: 8 }}>
          <input className="form-control" placeholder="New category name" value={newCategory} onChange={(e) => setNewCategory(e.target.value)} />
          <button className="btn btn-outline">Add Category</button>
        </form>
      </div>

      <div className="flex-between mb-16">
        <h4>Menu Items</h4>
        {!editing && <button className="btn btn-primary" onClick={startNewItem}>Add Menu Item</button>}
      </div>

      {editing && (
        <form className="card mb-16" onSubmit={handleSubmitItem}>
          <div className="form-row">
            <div className="form-group"><label>Name</label><input required className="form-control" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></div>
            <div className="form-group"><label>Price (Rs.)</label><input required type="number" step="0.01" className="form-control" value={form.price} onChange={(e) => setForm({ ...form, price: e.target.value })} /></div>
          </div>
          <div className="form-group"><label>Description</label><input className="form-control" value={form.description || ''} onChange={(e) => setForm({ ...form, description: e.target.value })} /></div>
          <div className="form-row">
            <div className="form-group">
              <label>Category</label>
              <select className="form-control" value={form.category_id} onChange={(e) => setForm({ ...form, category_id: e.target.value })}>
                <option value="">Uncategorised</option>
                {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </div>
            <div className="form-group"><label>Serving Size</label><input className="form-control" value={form.serving_size || ''} onChange={(e) => setForm({ ...form, serving_size: e.target.value })} /></div>
          </div>
          <div className="form-row">
            <div className="form-group"><label>Image URL</label><input className="form-control" value={form.image || ''} onChange={(e) => setForm({ ...form, image: e.target.value })} /></div>
            <div className="form-group"><label>Prep Time (minutes)</label><input type="number" className="form-control" value={form.prep_time_minutes || ''} onChange={(e) => setForm({ ...form, prep_time_minutes: e.target.value })} /></div>
          </div>
          <div className="form-group"><label>Customization Options (comma-separated)</label><input className="form-control" value={form.customization_options || ''} onChange={(e) => setForm({ ...form, customization_options: e.target.value })} /></div>
          <div className="form-row">
            <label style={{ display: 'flex', gap: 8 }}><input type="checkbox" checked={form.is_veg} onChange={(e) => setForm({ ...form, is_veg: e.target.checked })} /> Vegetarian</label>
            <label style={{ display: 'flex', gap: 8 }}><input type="checkbox" checked={form.is_available} onChange={(e) => setForm({ ...form, is_available: e.target.checked })} /> Available</label>
          </div>
          {error && <div className="alert alert-error">{error}</div>}
          <div className="flex-between">
            <button type="button" className="btn btn-ghost" onClick={() => setEditing(null)}>Cancel</button>
            <button className="btn btn-primary">Save Item</button>
          </div>
        </form>
      )}

      <div className="table-wrap">
        <table>
          <thead><tr><th>Name</th><th>Category</th><th>Price</th><th>Available</th><th></th></tr></thead>
          <tbody>
            {items.map((item) => (
              <tr key={item.id}>
                <td>{item.name}</td>
                <td>{categories.find((c) => c.id === item.category_id)?.name || '-'}</td>
                <td>Rs. {item.price}</td>
                <td>
                  <button className={`badge ${item.is_available ? 'badge-open' : 'badge-closed'}`} onClick={() => toggleAvailability(item)} style={{ border: 'none' }}>
                    {item.is_available ? 'Available' : 'Unavailable'}
                  </button>
                </td>
                <td style={{ display: 'flex', gap: 8 }}>
                  <button className="btn btn-ghost btn-sm" onClick={() => startEditItem(item)}>Edit</button>
                  <button className="btn btn-ghost btn-sm" onClick={() => viewHistory(item)}>Price history</button>
                  <button className="btn btn-ghost btn-sm" onClick={() => handleDelete(item.id)}>Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {historyFor && (
        <div className="modal-overlay" onClick={() => setHistoryFor(null)}>
          <div className="modal-box" onClick={(e) => e.stopPropagation()}>
            <h4>Price history - {historyFor.name}</h4>
            {history.length === 0 && <p>No price changes recorded yet.</p>}
            {history.length > 0 && (
              <table>
                <thead><tr><th>Changed</th><th>Old</th><th>New</th></tr></thead>
                <tbody>
                  {history.map((h) => (
                    <tr key={h.id}>
                      <td>{new Date(h.changed_at).toLocaleString()}</td>
                      <td>Rs. {h.old_price}</td>
                      <td>Rs. {h.new_price}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
            <button className="btn btn-ghost" onClick={() => setHistoryFor(null)}>Close</button>
          </div>
        </div>
      )}
    </div>
  )
}
