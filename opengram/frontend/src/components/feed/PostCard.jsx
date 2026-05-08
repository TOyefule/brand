import { useState, useRef, useCallback } from 'react'
import { Link } from 'react-router-dom'
import { toggleLike, toggleSave } from '../../api/posts'
import Avatar from '../shared/Avatar'
import { useAuthStore } from '../../store/authStore'

export default function PostCard({ post: initialPost }) {
  const [post, setPost] = useState(initialPost)
  const [heartVisible, setHeartVisible] = useState(false)
  const [likeDebounce, setLikeDebounce] = useState(null)
  const lastTap = useRef(0)
  const { user } = useAuthStore()

  const handleLike = useCallback(() => {
    // Optimistic update
    setPost(p => ({
      ...p,
      likedByMe: !p.likedByMe,
      likeCount: p.likedByMe ? p.likeCount - 1 : p.likeCount + 1,
    }))
    // Debounce API call
    if (likeDebounce) clearTimeout(likeDebounce)
    const t = setTimeout(() => toggleLike(post.id), 400)
    setLikeDebounce(t)
  }, [post.id, post.likedByMe, likeDebounce])

  const handleDoubleTap = useCallback(() => {
    const now = Date.now()
    if (now - lastTap.current < 300) {
      if (!post.likedByMe) handleLike()
      setHeartVisible(true)
      setTimeout(() => setHeartVisible(false), 900)
    }
    lastTap.current = now
  }, [post.likedByMe, handleLike])

  const handleSave = useCallback(() => {
    setPost(p => ({ ...p, savedByMe: !p.savedByMe }))
    toggleSave(post.id)
  }, [post.id])

  const paddingTop = post.aspectRatio === 'PORTRAIT' ? '125%' : '100%'

  return (
    <article className="bg-white border border-gray-200 md:rounded-lg mb-4 overflow-hidden">
      {/* Header */}
      <div className="flex items-center gap-3 px-3 py-2">
        <Link to={`/${post.user.username}`}>
          <Avatar src={post.user.avatarUrl} username={post.user.username} size="sm" />
        </Link>
        <Link to={`/${post.user.username}`} className="font-semibold text-sm hover:underline">
          {post.user.username}
        </Link>
      </div>

      {/* Image */}
      <div className="relative bg-black" style={{ paddingTop }} onClick={handleDoubleTap}>
        <img
          src={post.imageUrl}
          alt="post"
          className="absolute inset-0 w-full h-full object-cover"
          loading="lazy"
        />
        {heartVisible && (
          <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
            <svg className="w-24 h-24 text-white drop-shadow-lg animate-ping" fill="currentColor" viewBox="0 0 24 24">
              <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" />
            </svg>
          </div>
        )}
      </div>

      {/* Actions */}
      <div className="px-3 pt-2 pb-1 flex items-center gap-4">
        <button onClick={handleLike} className="transition-transform active:scale-110">
          <svg className={`w-7 h-7 ${post.likedByMe ? 'text-red-500 fill-current' : 'text-gray-900'}`}
            fill={post.likedByMe ? 'currentColor' : 'none'} stroke="currentColor" strokeWidth={2} viewBox="0 0 24 24">
            <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" />
          </svg>
        </button>
        <Link to={`/p/${post.id}`} className="text-gray-900">
          <svg className="w-7 h-7" fill="none" stroke="currentColor" strokeWidth={2} viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
          </svg>
        </Link>
        <button onClick={handleSave} className="ml-auto transition-transform active:scale-110">
          <svg className={`w-7 h-7 ${post.savedByMe ? 'text-gray-900 fill-current' : 'text-gray-900'}`}
            fill={post.savedByMe ? 'currentColor' : 'none'} stroke="currentColor" strokeWidth={2} viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" d="M5 5a2 2 0 012-2h10a2 2 0 012 2v16l-7-3.5L5 21V5z" />
          </svg>
        </button>
      </div>

      {/* Likes */}
      <div className="px-3 pb-1">
        <span className="font-semibold text-sm">{post.likeCount.toLocaleString()} likes</span>
      </div>

      {/* Caption */}
      {post.caption && (
        <div className="px-3 pb-1 text-sm">
          <Link to={`/${post.user.username}`} className="font-semibold mr-1">{post.user.username}</Link>
          <span className="text-gray-800">{post.caption}</span>
        </div>
      )}

      {/* Comments link */}
      {post.commentCount > 0 && (
        <div className="px-3 pb-2">
          <Link to={`/p/${post.id}`} className="text-sm text-gray-500">
            View all {post.commentCount} comments
          </Link>
        </div>
      )}
    </article>
  )
}
