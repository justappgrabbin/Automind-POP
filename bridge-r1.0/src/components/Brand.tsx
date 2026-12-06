export function BrandMark({ size = 34 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 40 40" fill="none" aria-hidden="true">
      <path d="M20 3 34.73 11.5v17L20 37 5.27 28.5v-17L20 3Z" stroke="currentColor" strokeWidth="1.5" />
      <path d="m20 10 8.66 5v10L20 30l-8.66-5V15L20 10Z" stroke="currentColor" strokeWidth="1.5" opacity=".65" />
      <circle cx="20" cy="20" r="3" fill="currentColor" />
      <path d="M20 3v7m14.73 1.5-6.06 3.5M34.73 28.5l-6.06-3.5M20 37v-7M5.27 28.5l6.06-3.5M5.27 11.5l6.06 3.5" stroke="currentColor" strokeWidth="1.5" />
    </svg>
  )
}
