import { useState, useEffect, useCallback } from 'react'
import { getFeed } from '../api/posts'
import PostCard from '../components/feed/PostCard'
import { useInfiniteScroll } from '../hooks/useInfiniteScroll'

export default function FeedPage() {
  const [posts, setPosts] = useState([])
  const [cursor, setCursor] = useState(null)
  const [hasMore, setHasMore] = useState(true)
  const [loading, setLoading] = useState(false)
  const [initial, setInitial] = useState(true)

  const loadMore = useCallback(async () => {
    if (loading || !hasMore) return
    setLoading(true)
    try {
      const page = await getFeed(cursor)
      setPosts(p => [...p, ...page.posts])
      setCursor(page.nextCursor)
      setHasMore(page.hasMore)
    } finally {
      setLoading(false)
      setInitial(false)
    }
  }, [cursor, hasMore, loading])

  useEffect(() => { loadMore() }, [])

  const sentinelRef = useInfiniteScroll(loadMore, hasMore)

  if (initial && loading) {
    return (
      <div className="flex justify-center py-16">
        <div className="w-8 h-8 border-2 border-gray-300 border-t-gray-700 rounded-full animate-spin" />
      </div>
    )
  }

  if (!initial && posts.length === 0) {
    return (
      <div className="flex flex-col items-center py-20 gap-3 text-gray-400">
        <svg className="w-16 h-16" fill="none" stroke="currentColor" strokeWidth={1} viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" d="M18 9a6 6 0 11-12 0 6 6 0 0112 0zM3 21a9 9 0 0118 0" />
        </svg>
        <p className="text-gray-700 font-semibold">Follow people to see their posts here.</p>
      </div>
    )
  }

  return (
    <div className="py-4">
      {posts.map(p => <PostCard key={p.id} post={p} />)}
      <div ref={sentinelRef} className="h-4" />
      {loading && !initial && (
        <div className="flex justify-center py-4">
          <div className="w-6 h-6 border-2 border-gray-300 border-t-gray-700 rounded-full animate-spin" />
        </div>
      )}
    </div>
  )
}
