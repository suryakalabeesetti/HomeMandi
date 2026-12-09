import { useCart } from '../context/CartContext.jsx'

export default function CartConflictModal() {
  const { conflict, resolveConflictReplace, resolveConflictCancel } = useCart()
  if (!conflict) return null

  return (
    <div className="modal-overlay">
      <div className="modal-box">
        <h3>Start a new order?</h3>
        <p className="muted">
          Your cart already has items from another restaurant. Home Mandi orders can only include items from one
          restaurant at a time. Clear your current cart to add items from <strong>{conflict.restaurant.name}</strong>?
        </p>
        <div className="flex-between mt-16">
          <button className="btn btn-ghost" onClick={resolveConflictCancel}>Keep current cart</button>
          <button className="btn btn-primary" onClick={resolveConflictReplace}>Clear & add new item</button>
        </div>
      </div>
    </div>
  )
}
