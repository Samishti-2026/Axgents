import { useEffect, useRef } from 'react'
import Message from './Message.jsx'
import TypingIndicator from './TypingIndicator.jsx'
import styles from './MessageList.module.css'

export default function MessageList({ messages, isThinking }) {
  const bottomRef = useRef(null)

  // Auto-scroll to bottom on new messages / tokens
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  return (
    <div className={styles.list} role="log" aria-live="polite" aria-label="Chat messages">
      {messages.map(msg => (
        <Message key={msg.id} message={msg} />
      ))}

      {/* Show typing indicator only while waiting for first token */}
      {isThinking && messages[messages.length - 1]?.content === '' && (
        <TypingIndicator />
      )}

      <div ref={bottomRef} />
    </div>
  )
}
