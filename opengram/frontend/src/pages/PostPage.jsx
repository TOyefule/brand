import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { getPost } from '../api/posts'
import Avatar from '../components/shared/Avatar'
import CommentSection from '../components/feed/CommentSection'

export default function PostPage() {
  const { id } = useParams()
  const [post, setPost] = useState(null)

  useEffect(() => {
    getPost(id).then(setPost)
  }, [id])

  if (!post) return (
    <div className="flex justify-center py-16">
      <div className="w-8 h-8 border-2 border-gray-300 border-t-gray-700 rounded-full animate-spin" />
    </div>
  )

  const paddingTop = post.aspectRatio === 'PORTRAIT' ? '125%' : '100%'

  return (
    <div className="bg-white border border-gray-200 md:rounded-lg overflow-hidden my-4">
      <div className="md:flex">
        {/* Image */}
        <div className="md:w-3/5 bg-black">
          <div className="relative" style={{ paddingTop }}>
            <img src={post.imageUrl} alt="" className="absolute inset-0 w-full h-full object-cover" />
          </div>
        </div>

        {/* Sidebar */}
        <div className="md:w-2/5 flex flex-col border-l border-gray-200">
          <div className="flex items-center gap-3 px-4 py-3 border-b border-gray-200">
            <Link to={`/${post.user.username}`}>
              <Avatar src={post.user.avatarUrl} username={post.user.username} size="sm" />
            </Link>
            <Link to={`/${post.user.username}`} className="font-semibold text-sm">{post.user.username}</Link>
          </div>

          {post.caption && (
            <div className="px-4 py-3 text-sm border-b border-gray-100">
              <Link to={`/${post.user.username}`} className="font-semibold mr-1">{post.user.username}</Link>
              <span>{post.caption}</span>
            </div>
          )}

          <div className="flex-1 overflow-y-auto px-4 py-3">
            <CommentSection postId={post.id} />
          </div>

          <div className="px-4 py-2 border-t border-gray-200 text-xs text-gray-400">
            {post.likeCount} likes · {new Date(post.createdAt).toLocaleDateString()}
          </div>
        </div>
      </div>
    </div>
  )
}
