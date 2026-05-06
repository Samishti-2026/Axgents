import { useRef, useEffect } from 'react'
// Tree-shakeable import
import SendHorizonal from 'lucide-react/dist/esm/icons/send-horizontal'
import styles from './ChatInput.module.css'

export default function ChatInput({ onSend, disabled }) {
  const textareaRef = useRef(null)

  // Auto-resize textarea
  const resize = () => {
    const el = textareaRef.current
    if (!el) return
    el.style.height = 'auto'
    el.style.height = Math.min(el.scrollHeight, 160) + 'px'
  }

  useEffect(() => {
    if (!disabled) textareaRef.current?.focus()
  }, [disabled])

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      submit()
    }
  }

  const submit = () => {
    const val = textareaRef.current?.value.trim()
    if (!val || disabled) return
    onSend(val)
    textareaRef.current.value = ''
    resize()
  }

  return (
    <div className={styles.area}>
      <div className={`${styles.wrapper} ${disabled ? styles.disabled : ''}`}>
        <textarea
          ref={textareaRef}
          className={styles.textarea}
          placeholder="Ask me anything…"
          rows={1}
          onInput={resize}
          onKeyDown={handleKeyDown}
          disabled={disabled}
          autoComplete="off"
          spellCheck
        />
        <button
          className={styles.sendBtn}
          onClick={submit}
          disabled={disabled}
          aria-label="Send message"
        >
          <SendHorizonal size={17} />
        </button>
      </div>
      <p className={styles.hint}>
        <kbd>Enter</kbd> to send · <kbd>Shift+Enter</kbd> for new line
      </p>
    </div>
  )
}
