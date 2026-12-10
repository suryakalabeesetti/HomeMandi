import { useState } from 'react'
import { useCart } from '../context/CartContext.jsx'
import ImageWithFallback from './ImageWithFallback.jsx'

export default function MenuItemCard({ item, restaurant }) {
  const { cart, addItem, updateQuantity } = useCart()
  const [customization, setCustomization] = useState('')

  const existing = cart.items.find((i) => i.menu_item_id === item.id && i.customization === (customization || null))
  const options = (item.customization_options || '').split(',').map((s) => s.trim()).filter(Boolean)

  const handleAdd = () => {
    addItem(
      { id: restaurant.id, name: restaurant.name },
      {
        menu_item_id: item.id,
        name: item.name,
        price: Number(item.price),
        quantity: 1,
        serving_size: item.serving_size,
        customization: customization || null,
        image: item.image,
      }
    )
  }

  return (
    <div className="food-card">
      <ImageWithFallback className="food-card-img" src={item.image} alt={item.name} />
      <div className="food-card-body">
        <h4>
          <span className={`veg-dot ${!item.is_veg ? 'nonveg-dot' : ''}`} />
          {item.name}
        </h4>
        <p className="food-card-desc">{item.description}</p>
        <div className="muted" style={{ fontSize: 12, marginBottom: 8 }}>{item.serving_size}</div>
        {options.length > 0 && (
          <select
            className="form-control"
            style={{ marginBottom: 8, padding: '6px 10px', fontSize: 13 }}
            value={customization}
            onChange={(e) => setCustomization(e.target.value)}
          >
            <option value="">Standard</option>
            {options.map((o) => (
              <option key={o} value={o}>{o}</option>
            ))}
          </select>
        )}
        <div className="food-card-footer">
          <strong>Rs. {Number(item.price).toFixed(0)}</strong>
          {!item.is_available ? (
            <span className="badge badge-closed">Unavailable</span>
          ) : existing ? (
            <div className="stepper">
              <button onClick={() => updateQuantity(item.id, customization || null, existing.quantity - 1)}>-</button>
              <span>{existing.quantity}</span>
              <button onClick={() => updateQuantity(item.id, customization || null, existing.quantity + 1)}>+</button>
            </div>
          ) : (
            <button className="btn btn-primary btn-sm" onClick={handleAdd}>Add</button>
          )}
        </div>
      </div>
    </div>
  )
}
