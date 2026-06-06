import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { getInbox } from '../api/conversations'
import Avatar from '../components/shared/Avatar'

export default function InboxPage() {
  const [conversations, setConversations] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getInbox().then(setConversations).finally(() => setLoading(false))
  }, [])

  if (loading) return (
    <div className="flex justify-center py-16">
      <div className="w-8 h-8 border-2 border-gray-300 border-t-gray-700 rounded-full animate-spin" />
    </div>
  )

  return (
    <div className="bg-white border-x border-gray-200 min-h-screen">
      <div className="px-4 py-4 border-b border-gray-200">
        <h2 className="text-base font-semibold">Messages</h2>
      </div>

      {conversations.length === 0 ? (
        <div className="flex flex-col items-center py-20 text-gray-400 gap-3">
          <svg className="w-16 h-16" fill="none" stroke="currentColor" strokeWidth={1} viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
          </svg>
          <p className="font-semibold text-gray-700">No messages yet</p>
          <p className="text-sm">Start a conversation from someone's profile.</p>
        </div>
      ) : (
        <ul>
          {conversations.map(c => (
            <li key={c.id}>
              <Link
                to={`/direct/${c.id}`}
                className="flex items-center gap-3 px-4 py-3 hover:bg-gray-50 transition-colors"
              >
                <Avatar src={c.otherUser.avatarUrl} username={c.otherUser.username} size="md" />
                <div className="flex-1 min-w-0">
                  <p className="font-semibold text-sm">{c.otherUser.username}</p>
                  {c.lastMessagePreview && (
                    <p className="text-xs text-gray-500 truncate">{c.lastMessagePreview}</p>
                  )}
                </div>
                {c.updatedAt && (
                  <span className="text-xs text-gray-400 flex-shrink-0">
                    {new Date(c.updatedAt).toLocaleDateString()}
                  </span>
                )}
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
