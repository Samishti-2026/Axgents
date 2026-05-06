import { useState, useEffect, useRef, useCallback } from 'react'
import Sidebar from './components/Sidebar.jsx'
import ChatHeader from './components/ChatHeader.jsx'
import MessageList from './components/MessageList.jsx'
import ChatInput from './components/ChatInput.jsx'
import { streamChat, clearMemory, fetchHealth } from './api/agent.js'
import styles from './App.module.css'

const WELCOME_MESSAGE = {
  id: 'welcome',
  role: 'agent',
  content: `Hi! I'm your **LangChain AI Agent** powered by Groq ⚡

Here's what I can do:
- 🧮 **Calculator** — evaluate math expressions
- 🔍 **Web Search** — find current information online
- 🕐 **Date & Time** — tell you the current date/time
- 💬 **Memory** — remember our conversation

What would you like to know?`,
  steps: [],
  timestamp: new Date(),
}

export default function App() {
  const [messages, setMessages]     = useState([WELCOME_MESSAGE])
  const [isThinking, setIsThinking] = useState(false)
  const [status, setStatus]         = useState('loading') // loading | online | offline | thinking
  const [model, setModel]           = useState('')
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const threadId = useRef('main-session')

  // Health check on mount
  useEffect(() => {
    fetchHealth()
      .then(data => { setModel(data.model); setStatus('online') })
      .catch(() => setStatus('offline'))
  }, [])

  // Memoize sidebar toggle to prevent unnecessary re-renders
  const toggleSidebar = useCallback(() => setSidebarOpen(o => !o), [])

  const handleSend = useCallback(async (text) => {
    if (!text.trim() || isThinking) return

    // Add user message
    const userMsg = { id: Date.now(), role: 'user', content: text, timestamp: new Date() }
    setMessages(prev => [...prev, userMsg])
    setIsThinking(true)
    setStatus('thinking')

    // Placeholder agent message (streams into it)
    const agentId = Date.now() + 1
    const agentMsg = { id: agentId, role: 'agent', content: '', steps: [], streaming: true, timestamp: new Date() }
    setMessages(prev => [...prev, agentMsg])

    await streamChat({
      message: text,
      threadId: threadId.current,
      onStep: (step) => {
        setMessages(prev => prev.map(m =>
          m.id === agentId
            ? { ...m, steps: [...m.steps, step] }
            : m
        ))
      },
      onToken: (token) => {
        setMessages(prev => prev.map(m =>
          m.id === agentId
            ? { ...m, content: m.content + token }
            : m
        ))
      },
      onDone: () => {
        setMessages(prev => prev.map(m =>
          m.id === agentId ? { ...m, streaming: false } : m
        ))
        setIsThinking(false)
        setStatus('online')
      },
      onError: (err) => {
        setMessages(prev => prev.map(m =>
          m.id === agentId
            ? { ...m, content: '', error: err, streaming: false }
            : m
        ))
        setIsThinking(false)
        setStatus('online')
      },
    })
  }, [isThinking])

  const handleClear = useCallback(async () => {
    try {
      await clearMemory(threadId.current)
    } catch { /* ignore */ }
    setMessages([{
      ...WELCOME_MESSAGE,
      id: Date.now(),
      content: 'Memory cleared. Starting fresh — what would you like to know?',
      timestamp: new Date(),
    }])
  }, [])

  return (
    <div className={styles.layout}>
      <Sidebar
        open={sidebarOpen}
        model={model}
        onClear={handleClear}
        onClose={() => setSidebarOpen(false)}
      />

      <div className={styles.main}>
        <ChatHeader
          status={status}
          onMenuToggle={toggleSidebar}
        />
        <MessageList messages={messages} isThinking={isThinking} />
        <ChatInput onSend={handleSend} disabled={isThinking} />
      </div>
    </div>
  )
}
