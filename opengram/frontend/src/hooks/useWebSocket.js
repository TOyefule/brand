import { useEffect, useRef, useCallback } from 'react'
import { Client } from '@stomp/stompjs'
import SockJS from 'sockjs-client'
import { useAuthStore } from '../store/authStore'

export function useWebSocket(onMessage, onTyping, onRead) {
  const token = useAuthStore(s => s.token)
  const clientRef = useRef(null)

  useEffect(() => {
    if (!token) return
    const stompClient = new Client({
      webSocketFactory: () => new SockJS('/ws/chat'),
      connectHeaders: { Authorization: `Bearer ${token}` },
      reconnectDelay: 5000,
      onConnect: () => {
        stompClient.subscribe('/user/queue/messages', frame => {
          onMessage?.(JSON.parse(frame.body))
        })
        stompClient.subscribe('/user/queue/typing', frame => {
          onTyping?.(JSON.parse(frame.body))
        })
        stompClient.subscribe('/user/queue/read', frame => {
          onRead?.(JSON.parse(frame.body))
        })
      },
    })
    stompClient.activate()
    clientRef.current = stompClient
    return () => stompClient.deactivate()
  }, [token])

  const sendMessage = useCallback((recipientId, text) => {
    clientRef.current?.publish({
      destination: '/app/chat.send',
      body: JSON.stringify({ recipientId, text }),
    })
  }, [])

  const sendTyping = useCallback((recipientId, typing) => {
    clientRef.current?.publish({
      destination: '/app/chat.typing',
      body: JSON.stringify({ recipientId, typing }),
    })
  }, [])

  const sendRead = useCallback((conversationId, otherUserId) => {
    clientRef.current?.publish({
      destination: '/app/chat.read',
      body: JSON.stringify({ conversationId, otherUserId }),
    })
  }, [])

  return { sendMessage, sendTyping, sendRead }
}
