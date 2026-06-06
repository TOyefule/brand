import { Link } from 'react-router-dom'

export default function PostGrid({ posts }) {
  if (!posts?.length) {
    return (
      <div className="flex flex-col items-center py-16 text-gray-400">
        <svg className="w-16 h-16 mb-3" fill="none" stroke="currentColor" strokeWidth={1} viewBox="0 0 24 24">
          <rect x="3" y="3" width="18" height="18" rx="2" />
          <circle cx="8.5" cy="8.5" r="1.5" />
          <path strokeLinecap="round" strokeLinejoin="round" d="M21 15l-5-5L5 21" />
        </svg>
        <p className="font-semibold">No Posts Yet</p>
      </div>
    )
  }

  return (
    <div className="grid grid-cols-3 gap-0.5">
      {posts.map(post => (
        <Link key={post.id} to={`/p/${post.id}`} className="relative aspect-square bg-gray-100 overflow-hidden group">
          <img
            src={post.imageUrl}
            alt=""
            className="w-full h-full object-cover transition-opacity group-hover:opacity-90"
            loading="lazy"
          />
          <div className="absolute inset-0 bg-black/30 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center gap-4 text-white text-sm font-semibold">
            <span>♥ {post.likeCount}</span>
            <span>💬 {post.commentCount}</span>
          </div>
        </Link>
      ))}
    </div>
  )
}
