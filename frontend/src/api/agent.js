/**
 * Agent API client
 * Communicates with the FastAPI backend at /chat, /chat/stream, /clear, /health
 */

const BASE = ''  // Vite proxy handles routing to http://localhost:8000

/**
 * Fetch health info (model name, status)
 */
export async function fetchHealth() {
  const res = await fetch(`${BASE}/health`)
  if (!res.ok) throw new Error('Backend offline')
  return res.json()
}

/**
 * Stream a chat message via SSE.
 * Calls onStep(step) for each tool use, onToken(text) for each word,
 * onDone() when complete, onError(msg) on failure.
 */
export async function streamChat({ message, threadId = 'main-session', onStep, onToken, onDone, onError }) {
  try {
    const res = await fetch(`${BASE}/chat/stream`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, thread_id: threadId }),
    })

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }))
      throw new Error(err.detail || 'Request failed')
    }

    const reader = res.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() // keep incomplete line

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue
        const jsonStr = line.slice(6).trim()
        if (!jsonStr) continue

        let event
        try { event = JSON.parse(jsonStr) } catch { continue }

        if (event.type === 'step')  onStep?.(event)
        if (event.type === 'token') onToken?.(event.content)
        if (event.type === 'done')  onDone?.()
        if (event.type === 'error') onError?.(event.message)
      }
    }
  } catch (err) {
    onError?.(err.message)
  }
}

/**
 * Clear conversation memory on the backend
 */
export async function clearMemory(threadId = 'main-session') {
  const res = await fetch(`${BASE}/clear`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ thread_id: threadId }),   // matches ClearRequest model
  })
  if (!res.ok) throw new Error('Failed to clear memory')
  return res.json()
}
