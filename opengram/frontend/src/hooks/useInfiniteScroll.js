import { useEffect, useRef } from 'react'

export function useInfiniteScroll(onLoadMore, hasMore) {
  const sentinelRef = useRef(null)

  useEffect(() => {
    if (!hasMore) return
    const observer = new IntersectionObserver(
      entries => { if (entries[0].isIntersecting) onLoadMore() },
      { threshold: 0.1 }
    )
    const el = sentinelRef.current
    if (el) observer.observe(el)
    return () => { if (el) observer.unobserve(el) }
  }, [onLoadMore, hasMore])

  return sentinelRef
}
