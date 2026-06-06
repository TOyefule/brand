import { useState, useEffect, useRef, useCallback } from 'react'
import { useParams } from 'react-router-dom'
import { getMessages, markRead } from '../api/conversations'
import { useWebSocket } from '../hooks/useWebSocket'
import { useAuthStore } from '../store/authStore'
import Avatar from '../components/shared/Avatar'

export default function ChatPage() {
  const { id } = useParams()
  const convId = Number(id)
  const [messages, setMessages] = useState([])
  const [text, setText] = useState('')
  const [otherUser, setOtherUser] = useState(null)
  const [typingVisible, setTypingVisible] = useState(false)
  const [cursor, setCursor] = useState(null)
  const [hasMore, setHasMore] = useState(true)
  const bottomRef = useRef(null)
  const typingTimer = useRef(null)
  const { user: me } = useAuthStore()

  const handleNewMessage = useCallback((msg) => {
    if (msg.conversationId !== convId) return
    setMessages(prev => [...prev, msg])
    setTimeout(() => bottomRef.current?.scrollIntoView({ behavior: 'smooth' }), 50)
  }, [convId])

  const handleTyping = useCallback((ev) => {
    if (ev.typing) {
      setTypingVisible(true)
      clearTimeout(typingTimer.current)
      typingTimer.current = setTimeout(() => setTypingVisible(false), 3000)
    } else {
      setTypingVisible(false)
    }
  }, [])

  const { sendMessage, sendTyping, sendRead } = useWebSocket(handleNewMessage, handleTyping)

  useEffect(() => {
    getMessages(convId).then(page => {
      const sorted = [...page.messages].reverse()
      setMessages(sorted)
      setCursor(page.nextCursor)
      setHasMore(page.hasMore)
      if (sorted.length > 0) setOtherUser(
        sorted[0].sender.id !== me?.id ? sorted[0].sender : null
      )
      setTimeout(() => bottomRef.current?.scrollIntoView(), 100)
      markRead(convId)
    })
  }, [convId])

  async function loadOlder() {
    if (!hasMore || !cursor) return
    const page = await getMessages(convId, cursor)
    const sorted = [...page.messages].reverse()
    setMessages(prev => [...sorted, ...prev])
    setCursor(page.nextCursor)
    setHasMore(page.hasMore)
  }

  function handleSend(e) {
    e.preventDefault()
    if (!text.trim() || !otherUser) return
    sendMessage(otherUser.id, text.trim())
    // Optimistic local message
    setMessages(prev => [...prev, {
      id: Date.now(),
      conversationId: convId,
      sender: { id: me.id, username: me.username, avatarUrl: me.avatarUrl },
      textContent: text.trim(),
      isRead: false,
      createdAt: new Date().toISOString(),
      _optimistic: true,
    }])
    setText('')
    setTimeout(() => bottomRef.current?.scrollIntoView({ behavior: 'smooth' }), 50)
  }

  let typingTimeout = null
  function handleTypingInput(e) {
    setText(e.target.value)
    if (!otherUser) return
    sendTyping(otherUser.id, true)
    clearTimeout(typingTimeout)
    typingTimeout = setTimeout(() => sendTyping(otherUser.id, false), 1500)
  }

  return (
    <div className="flex flex-col h-[calc(100vh-3.5rem)] bg-white border-x border-gray-200">
      {/* Header */}
      <div className="flex items-center gap-3 px-4 py-3 border-b border-gray-200">
        {otherUser && (
          <>
            <Avatar src={otherUser.avatarUrl} username={otherUser.username} size="sm" />
            <span className="font-semibold text-sm">{otherUser.username}</span>
          </>
        )}
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-4 py-4 space-y-2">
        {hasMore && (
          <button onClick={loadOlder} className="block mx-auto text-xs text-blue-500 hover:underline mb-2">
            Load earlier messages
          </button>
        )}
        {messages.map(msg => {
          const isMine = msg.sender.username === me?.username
          return (
            <div key={msg.id} className={`flex items-end gap-2 ${isMine ? 'flex-row-reverse' : ''}`}>
              {!isMine && <Avatar src={msg.sender.avatarUrl} username={msg.sender.username} size="sm" />}
              <div className={`max-w-xs px-3 py-2 rounded-2xl text-sm ${
                isMine
                  ? `bg-blue-500 text-white rounded-br-sm ${msg._optimistic ? 'opacity-70' : ''}`
                  : 'bg-gray-100 text-gray-900 rounded-bl-sm'
              }`}>
                {msg.textContent}
              </div>
            </div>
          )
        })}

        {typingVisible && (
          <div className="flex items-end gap-2">
            <div className="bg-gray-100 px-4 py-2 rounded-2xl rounded-bl-sm">
              <span className="flex gap-1 items-center h-4">
                {[0, 1, 2].map(i => (
                  <span key={i} className="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce"
                    style={{ animationDelay: `${i * 0.15}s` }} />
                ))}
              </span>
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <form onSubmit={handleSend} className="flex items-center gap-2 px-4 py-3 border-t border-gray-200">
        <input
          value={text}
          onChange={handleTypingInput}
          placeholder="Message…"
          maxLength={4000}
          className="flex-1 border border-gray-300 rounded-full px-4 py-2 text-sm focus:outline-none focus:border-gray-400"
        />
        <button
          type="submit"
          disabled={!text.trim()}
          className="text-blue-500 font-semibold text-sm disabled:opacity-40"
        >
          Send
        </button>
      </form>
    </div>
  )
}
