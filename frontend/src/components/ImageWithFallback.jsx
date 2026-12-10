const FALLBACK_SRC = '/images/placeholder-food.webp'

// Renders `src` and transparently swaps in a local placeholder if it's missing or fails to
// load (broken URL, 404, slow/unreachable host) - so the UI never shows a broken-image icon.
export default function ImageWithFallback({ src, alt, className, style, onLoad, ...rest }) {
  return (
    <img
      className={className}
      style={style}
      src={src || FALLBACK_SRC}
      alt={alt}
      onError={(e) => {
        if (e.target.src.endsWith(FALLBACK_SRC)) return
        e.target.onerror = null
        e.target.src = FALLBACK_SRC
      }}
      onLoad={onLoad}
      {...rest}
    />
  )
}
