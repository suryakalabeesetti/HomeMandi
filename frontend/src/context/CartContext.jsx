import { createContext, useContext, useEffect, useState, useCallback } from 'react'

const CartContext = createContext(null)
const STORAGE_KEY = 'hm_cart'

function loadCart() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    return raw ? JSON.parse(raw) : { restaurant: null, items: [] }
  } catch {
    return { restaurant: null, items: [] }
  }
}

export function CartProvider({ children }) {
  const [cart, setCart] = useState(loadCart)
  const [conflict, setConflict] = useState(null) // holds the pending {restaurant, item} when switching restaurants

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(cart))
  }, [cart])

  const addItem = useCallback((restaurant, item) => {
    setCart((prev) => {
      if (prev.restaurant && prev.restaurant.id !== restaurant.id && prev.items.length > 0) {
        setConflict({ restaurant, item })
        return prev
      }
      const items = [...prev.items]
      const idx = items.findIndex((i) => i.menu_item_id === item.menu_item_id && i.customization === item.customization)
      if (idx >= 0) {
        items[idx] = { ...items[idx], quantity: items[idx].quantity + item.quantity }
      } else {
        items.push(item)
      }
      return { restaurant, items }
    })
  }, [])

  const resolveConflictReplace = useCallback(() => {
    if (!conflict) return
    setCart({ restaurant: conflict.restaurant, items: [conflict.item] })
    setConflict(null)
  }, [conflict])

  const resolveConflictCancel = useCallback(() => setConflict(null), [])

  const updateQuantity = useCallback((menu_item_id, customization, quantity) => {
    setCart((prev) => {
      if (quantity <= 0) {
        const items = prev.items.filter((i) => !(i.menu_item_id === menu_item_id && i.customization === customization))
        return { restaurant: items.length ? prev.restaurant : null, items }
      }
      const items = prev.items.map((i) =>
        i.menu_item_id === menu_item_id && i.customization === customization ? { ...i, quantity } : i
      )
      return { ...prev, items }
    })
  }, [])

  const removeItem = useCallback((menu_item_id, customization) => {
    setCart((prev) => {
      const items = prev.items.filter((i) => !(i.menu_item_id === menu_item_id && i.customization === customization))
      return { restaurant: items.length ? prev.restaurant : null, items }
    })
  }, [])

  const clearCart = useCallback(() => setCart({ restaurant: null, items: [] }), [])

  const itemCount = cart.items.reduce((sum, i) => sum + i.quantity, 0)

  return (
    <CartContext.Provider
      value={{ cart, addItem, updateQuantity, removeItem, clearCart, itemCount, conflict, resolveConflictReplace, resolveConflictCancel }}
    >
      {children}
    </CartContext.Provider>
  )
}

export function useCart() {
  return useContext(CartContext)
}
