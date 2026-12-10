import { QueryClient } from '@tanstack/react-query'

// Single shared client for the whole app (all three portals) so that, for example, a
// restaurant owner editing their menu can invalidate the exact cache entries a customer
// browsing that same restaurant is holding.
//
// staleTime > 0 is what makes navigating back to an already-visited page instant: React
// Query serves the cached data immediately with no loading state, and only refetches
// quietly in the background once the data is older than staleTime - it never blocks the UI.
export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      gcTime: 10 * 60_000,
      retry: 1,
      refetchOnWindowFocus: true,
      refetchOnReconnect: true,
    },
  },
})

// Central, typo-proof query key factories - also used by mutation handlers elsewhere
// (restaurant-owner menu edits, admin restaurant approval) to invalidate exactly the
// right cached entries when the underlying data changes.
export const queryKeys = {
  restaurants: (filters) => ['restaurants', filters || {}],
  cities: () => ['cities'],
  restaurant: (id) => ['restaurant', String(id)],
  restaurantOffers: (id) => ['restaurant-offers', String(id)],
  restaurantReviews: (id) => ['restaurant-reviews', String(id)],
  coupons: () => ['coupons'],
  addresses: () => ['addresses'],
  orders: () => ['orders'],
  order: (id) => ['order', String(id)],
  returns: () => ['returns'],
  profile: () => ['profile'],
}

// Call after any mutation (menu item edited, price changed, availability toggled,
// restaurant profile/status updated) that should invalidate what customers see for that
// restaurant - safe to call from anywhere since queryClient is a singleton.
export function invalidateRestaurant(id) {
  queryClient.invalidateQueries({ queryKey: queryKeys.restaurant(id) })
  queryClient.invalidateQueries({ queryKey: ['restaurants'] })
}
