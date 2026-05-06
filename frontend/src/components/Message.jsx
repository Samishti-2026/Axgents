import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { oneDark } from 'react-syntax-highlighter/dist/esm/styles/prism'
import { useState, memo } from 'react'
import ToolStep from './ToolStep.jsx'
import styles from './Message.module.css'

// Code block with copy button
function CodeBlock({ language, children }) {
  const [copied, setCopied] = useState(false)

  const handleCopy = () => {
    navigator.clipboard.writeText(String(children))
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div style={{ position: 'relative' }}>
      <button
        onClick={handleCopy}
        className={styles.copyBtn}
        title="Copy code"
      >
        {copied ? '✓ Copied' : '📋 Copy'}
      </button>
      <SyntaxHighlighter
        style={oneDark}
        language={language}
        PreTag="div"
        customStyle={{ borderRadius: '8px', fontSize: '0.82rem', margin: '8px 0', paddingTop: '40px' }}
      >
        {String(children).replace(/\n$/, '')}
      </SyntaxHighlighter>
    </div>
  )
}

// Memoize to prevent unnecessary re-renders
const Message = memo(function Message({ message }) {
  const isUser = message.role === 'user'
  const [showSteps, setShowSteps] = useState(false)

  // Deduplicate steps by tool name to avoid showing repeated calls
  const uniqueTools = message.steps
    ? [...new Set(message.steps.map(s => s.tool))]
    : []

  return (
    <div className={`${styles.row} ${isUser ? styles.userRow : styles.agentRow}`}>
      <div className={`${styles.avatar} ${isUser ? styles.userAvatar : styles.agentAvatar}`}>
        {isUser ? '👤' : '🤖'}
      </div>

      <div className={`${styles.bubble} ${isUser ? styles.userBubble : styles.agentBubble}`}>

        {/* Answer first — always shown prominently */}
        {message.error ? (
          <div className={styles.error}>⚠️ {message.error}</div>
        ) : isUser ? (
          <p className={styles.userText}>{message.content}</p>
        ) : (
          <div className={styles.markdown}>
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              components={{
                code({ node, inline, className, children, ...props }) {
                  const match = /language-(\w+)/.exec(className || '')
                  return !inline && match ? (
                    <CodeBlock language={match[1]}>
                      {children}
                    </CodeBlock>
                  ) : (
                    <code className={styles.inlineCode} {...props}>
                      {children}
                    </code>
                  )
                },
              }}
            >
              {message.content}
            </ReactMarkdown>
            {message.streaming && <span className={styles.cursor} />}
          </div>
        )}

        {/* Tool usage pill — collapsed by default, expandable */}
        {!isUser && uniqueTools.length > 0 && !message.streaming && (
          <div className={styles.toolsRow}>
            <button
              className={styles.toolsPill}
              onClick={() => setShowSteps(v => !v)}
            >
              🔧 {uniqueTools.join(', ')} · {showSteps ? 'hide' : 'show'} details
            </button>

            {showSteps && (
              <div className={styles.steps}>
                {message.steps.map((step, i) => (
                  <ToolStep key={i} step={step} />
                ))}
              </div>
            )}
          </div>
        )}

        <span className={styles.time}>
          {message.timestamp?.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </span>
      </div>
    </div>
  )
}, (prevProps, nextProps) => {
  // Only re-render if message content, steps, or streaming state changes
  const prev = prevProps.message
  const next = nextProps.message
  return (
    prev.id === next.id &&
    prev.content === next.content &&
    prev.streaming === next.streaming &&
    prev.steps?.length === next.steps?.length &&
    prev.error === next.error
  )
})

export default Message
