// Cities Home Mandi serves (or plans to serve soon). Telangana cities first, then the
// popular Andhra Pradesh coastal cities.
export const LOCATIONS = [
  'Hyderabad',
  'Secunderabad',
  'Visakhapatnam (Vizag)',
  'Srikakulam',
  'Rajahmundry',
  'Kakinada',
  'Vijayawada',
  'Guntur',
  'Tirupati',
]

// The value actually stored against a restaurant's `city` field in the database -
// "Visakhapatnam (Vizag)" in the picker maps to the plain "Visakhapatnam" used in data.
export function toCityFilterValue(location) {
  if (location.startsWith('Visakhapatnam')) return 'Visakhapatnam'
  return location
}
