import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { getComments, addComment } from '../../api/posts'
import Avatar from '../shared/Avatar'
import { useAuthStore } from '../../store/authStore'

export default function CommentSection({ postId }) {
  const [comments, setComments] = useState([])
  const [text, setText] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const { user } = useAuthStore()

  useEffect(() => {
    getComments(postId).then(setComments)
  }, [postId])

  async function handleSubmit(e) {
    e.preventDefault()
    if (!text.trim() || submitting) return
    setSubmitting(true)
    const comment = await addComment(postId, text.trim())
    setComments(c => [...c, comment])
    setText('')
    setSubmitting(false)
  }

  return (
    <div className="flex flex-col gap-2">
      <div className="flex flex-col gap-3 max-h-64 overflow-y-auto scrollbar-hide">
        {comments.map(c => (
          <div key={c.id} className="flex gap-2 text-sm">
            <Avatar src={c.user.avatarUrl} username={c.user.username} size="sm" />
            <div>
              <Link to={`/${c.user.username}`} className="font-semibold mr-1">{c.user.username}</Link>
              <span className="text-gray-800">{c.text}</span>
            </div>
          </div>
        ))}
      </div>
      <form onSubmit={handleSubmit} className="flex items-center gap-2 border-t pt-2">
        <Avatar src={user?.avatarUrl} username={user?.username} size="sm" />
        <input
          value={text}
          onChange={e => setText(e.target.value)}
          maxLength={2200}
          placeholder="Add a comment…"
          className="flex-1 text-sm outline-none bg-transparent"
        />
        <button
          type="submit"
          disabled={!text.trim() || submitting}
          className="text-blue-500 font-semibold text-sm disabled:opacity-40"
        >
          Post
        </button>
      </form>
    </div>
  )
}
