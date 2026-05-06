# LangChain AI Agent — Full Project Documentation

> A step-by-step guide to every file, concept, and decision in this project.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Architecture Diagram](#2-architecture-diagram)
3. [Tech Stack](#3-tech-stack)
4. [Project Structure](#4-project-structure)
5. [Setup & Running](#5-setup--running)
6. [Backend — Step by Step](#6-backend--step-by-step)
   - [.env / .env.example](#env--envexample)
   - [tools/](#tools)
   - [agent.py](#agentpy)
   - [server.py](#serverpy)
   - [main.py](#mainpy)
7. [Frontend — Step by Step](#7-frontend--step-by-step)
   - [vite.config.js](#viteconfigjs)
   - [src/main.jsx](#srcmainjsx)
   - [src/index.css](#srcindexcss)
   - [src/api/agent.js](#srcapiagentjs)
   - [src/App.jsx](#srcappjsx)
   - [src/components/](#srccomponents)
8. [Data Flow — Request Lifecycle](#8-data-flow--request-lifecycle)
9. [API Reference](#9-api-reference)
10. [How the Agent Reasons](#10-how-the-agent-reasons)
11. [Memory System](#11-memory-system)
12. [Adding a New Tool](#12-adding-a-new-tool)
13. [Common Issues & Fixes](#13-common-issues--fixes)

---

## 1. Project Overview

This project is a **full-stack AI agent** — a chatbot that can reason, use tools, and remember conversations. It is built in two layers:

| Layer | Technology | Purpose |
|---|---|---|
| Backend | Python + FastAPI + LangGraph | Runs the AI agent, exposes REST API |
| Frontend | React + Vite | Chat UI that streams responses |

The agent uses **Groq** as the LLM provider (ultra-fast inference) and follows a **ReAct loop**: it thinks about what to do, picks a tool if needed, observes the result, and gives a final answer.

---

## 2. Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                    Browser (React UI)                    │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────────┐  │
│  │ Sidebar  │  │ MessageList  │  │    ChatInput      │  │
│  └──────────┘  └──────────────┘  └───────────────────┘  │
│                        │  SSE stream / fetch             │
└────────────────────────┼────────────────────────────────┘
                         │ HTTP (proxied by Vite dev server)
                         ▼
┌─────────────────────────────────────────────────────────┐
│              FastAPI Server  (port 8001)                 │
│                                                          │
│   POST /chat/stream ──► event_generator()                │
│   POST /chat        ──► run_agent()                      │
│   POST /clear       ──► clear_memory()                   │
│   GET  /health      ──► {"status":"ok","model":"..."}    │
└──────────────────────────┬──────────────────────────────┘
                           │ calls
                           ▼
┌─────────────────────────────────────────────────────────┐
│              LangGraph ReAct Agent  (agent.py)           │
│                                                          │
│   ┌─────────────────────────────────────────────────┐   │
│   │  MemorySaver  (in-memory conversation history)  │   │
│   └─────────────────────────────────────────────────┘   │
│                           │                              │
│   ┌───────────────────────▼─────────────────────────┐   │
│   │              ChatGroq LLM (Groq API)             │   │
│   │         model: llama-3.1-8b-instant              │   │
│   └───────────────────────┬─────────────────────────┘   │
│                           │ tool calls                   │
│          ┌────────────────┼────────────────┐             │
│          ▼                ▼                ▼             │
│   ┌────────────┐  ┌────────────┐  ┌──────────────┐      │
│   │ calculator │  │ web_search │  │ get_datetime │      │
│   └────────────┘  └────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
                    Groq Cloud API
                 (llama-3.1-8b-instant)
```

---

## 3. Tech Stack

### Backend
| Package | Version | What it does |
|---|---|---|
| `langchain` | 0.2.16 | Core framework — chains, tools, prompts |
| `langchain-groq` | 0.1.9 | Connects LangChain to Groq's API |
| `langchain-community` | 0.2.16 | Community integrations (utilities) |
| `langgraph` | latest | Builds the ReAct agent as a stateful graph |
| `fastapi` | 0.112.0 | Web framework — REST API + SSE streaming |
| `uvicorn` | 0.30.6 | ASGI server that runs FastAPI |
| `python-dotenv` | 1.0.1 | Loads `.env` file into environment variables |
| `ddgs` / `duckduckgo-search` | latest | DuckDuckGo web search (no API key needed) |

### Frontend
| Package | What it does |
|---|---|
| `react` + `react-dom` | UI library |
| `vite` | Build tool + dev server with HMR |
| `@vitejs/plugin-react` | Babel-based React transform for Vite |
| `react-markdown` | Renders markdown in chat bubbles |
| `remark-gfm` | GitHub Flavored Markdown (tables, strikethrough) |
| `react-syntax-highlighter` | Syntax-highlighted code blocks |
| `lucide-react` | Icon library (Menu, Send, Trash2, etc.) |

---

## 4. Project Structure

```
ai-agent/
│
├── .env                        ← Your actual secrets (never commit this)
├── .env.example                ← Template showing required env vars
├── .gitignore                  ← Git ignore rules
├── requirements.txt            ← Python dependencies
│
├── agent.py                    ← Core AI agent (LLM + memory + tools)
├── server.py                   ← FastAPI web server (REST + SSE)
├── main.py                     ← CLI chat interface (terminal only)
│
├── tools/
│   ├── __init__.py             ← Exports ALL_TOOLS list
│   ├── calculator.py           ← Math expression evaluator
│   ├── web_search.py           ← DuckDuckGo web search
│   └── datetime_tool.py        ← Current date/time
│
├── README.md                   ← Quick start guide
├── DOCUMENTATION.md            ← This comprehensive guide
│
└── frontend/                   ← React + Vite frontend
    ├── index.html              ← HTML shell (just <div id="root">)
    ├── vite.config.js          ← Vite config + API proxy rules
    ├── package.json            ← npm dependencies
    └── src/
        ├── main.jsx            ← React entry point
        ├── index.css           ← Global CSS variables + reset
        ├── App.jsx             ← Root component (state + logic)
        ├── App.module.css      ← Layout styles
        ├── api/
        │   └── agent.js        ← All fetch calls to the backend
        └── components/
            ├── ErrorBoundary.jsx    ← Error handling wrapper
            ├── Sidebar.jsx          ← Left panel (tools, model, clear)
            ├── ChatHeader.jsx       ← Top bar (title + status dot)
            ├── MessageList.jsx      ← Scrollable message feed
            ├── Message.jsx          ← Single message bubble (markdown)
            ├── ToolStep.jsx         ← Collapsible tool-use card
            ├── TypingIndicator.jsx  ← Bouncing dots while thinking
            └── ChatInput.jsx        ← Textarea + send button
```

---

## 5. Setup & Running

### Step 1 — Install Python dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Configure environment
```bash
# Copy the template
cp .env.example .env

# .env contains:
GROQ_API_KEY=your_key_here
GROQ_MODEL=llama-3.1-8b-instant
```
Get a free API key at https://console.groq.com

### Step 3 — Install frontend dependencies
```bash
npm install --prefix frontend
```

### Step 4 — Start the backend
```bash
python server.py
# Runs on http://localhost:8001
```

### Step 5 — Start the frontend
```bash
npm run dev --prefix frontend
# Runs on http://localhost:5173
```

Open **http://localhost:5173** in your browser.

### Alternative — CLI only (no browser needed)
```bash
python main.py
```

---

## 6. Backend — Step by Step

### `.env` / `.env.example`

**Location:** project root  
**Purpose:** Store secrets and configuration outside of code.

```dotenv
GROQ_API_KEY=gsk_...          # Your Groq API key
GROQ_MODEL=llama-3.1-8b-instant  # Which LLM to use
```

- `.env` is your real file — **never commit it to git**
- `.env.example` is a safe template to share with teammates
- `python-dotenv` loads these into `os.environ` at startup via `load_dotenv()`
- Used in `agent.py` and `server.py` via `os.getenv("GROQ_API_KEY")`

---

### `tools/`

Each tool is a Python function decorated with `@tool` from LangChain. The decorator:
1. Reads the function's **docstring** — this becomes the tool description the LLM reads to decide when to use it
2. Reads the **type hints** — tells the LLM what input format to provide
3. Wraps it so LangGraph can call it automatically

#### `tools/calculator.py`
```
Used when: user asks a math question ("what is 25 * 48?")
Input:     a Python math expression string ("25 * 48")
Output:    the result as a string ("1200")
Safety:    uses eval() with restricted builtins — only math module functions allowed
```

#### `tools/web_search.py`
```
Used when: user asks about current events or facts the LLM may not know
Input:     a search query string
Output:    top 3 DuckDuckGo results (title + snippet)
Fallback:  if search fails, returns a message telling the LLM to answer from its own knowledge
           (this prevents the agent from retrying in a loop)
```

#### `tools/datetime_tool.py`
```
Used when: user asks "what time is it?" or "what's today's date?"
Input:     optional format string (default: "%Y-%m-%d %H:%M:%S")
Output:    current datetime as a formatted string
```

#### `tools/__init__.py`
```python
ALL_TOOLS = [calculator, web_search, get_current_datetime]
```
This list is imported by `agent.py` and passed to the LangGraph agent. Adding a tool here makes it available to the agent automatically.

---

### `agent.py`

**The brain of the project.** This file builds the AI agent.

#### Key concepts used:

**`ChatGroq`** — the LLM  
Connects to Groq's API. `temperature=0` means deterministic (no randomness) — good for factual tasks.

**`MemorySaver`** — conversation memory  
LangGraph's built-in in-memory checkpointer. Stores the full message history per `thread_id`. When you send a new message, the entire history is included in the LLM context automatically.

**`create_react_agent`** — the agent graph  
Builds a LangGraph state machine with this loop:
```
User message
    ↓
LLM decides: answer directly OR call a tool
    ↓ (if tool)
Tool executes → result returned to LLM
    ↓
LLM decides again (loop until no more tool calls)
    ↓
Final answer returned
```

**`run_agent()`** — invoke the agent  
Takes a message string, runs the agent, extracts:
- `output` — the final text answer
- `steps` — which tools were used (deduplicated)

**`clear_memory()`** — reset conversation  
Removes the thread's state from `MemorySaver.storage`.

**`DEFAULT_THREAD_ID = "main-session"`**  
All browser sessions share one thread. To support multiple users, pass a unique `thread_id` per user.

---

### `server.py`

**The API layer.** Wraps the agent in a FastAPI web server.

#### Endpoints

| Method | Path | What it does |
|---|---|---|
| `GET` | `/health` | Returns `{"status":"ok","model":"..."}` — used by the UI to show the status dot |
| `POST` | `/chat` | Runs the agent, returns the full response at once (JSON) |
| `POST` | `/chat/stream` | Runs the agent, streams the response word-by-word via SSE |
| `POST` | `/clear` | Clears the agent's memory for a thread |
| `GET` | `/` | Serves the legacy HTML frontend |
| `GET` | `/static/*` | Serves static files from `frontend/` folder |

#### SSE Streaming (`/chat/stream`)

Server-Sent Events (SSE) is a one-way stream from server to browser. The server sends events in this format:
```
data: {"type": "step", "tool": "calculator", "input": "...", "output": "60"}\n\n
data: {"type": "token", "content": "The "}\n\n
data: {"type": "token", "content": "answer "}\n\n
data: {"type": "done"}\n\n
```

Event types:
- `step` — a tool was used (sent before the answer)
- `token` — one word of the answer (creates the typing effect)
- `done` — stream is complete
- `error` — something went wrong

The agent runs in `asyncio.to_thread()` because LangGraph's `.invoke()` is synchronous (blocking). This prevents it from blocking FastAPI's async event loop.

#### Pydantic Models
```python
class ChatRequest:   message: str, thread_id: str
class ClearRequest:  thread_id: str
class ChatResponse:  response: str, steps: list[dict]
```
FastAPI uses these to validate incoming JSON and serialize outgoing JSON automatically.

---

### `main.py`

A simple **terminal chat loop** — no browser needed. Useful for testing the agent without starting the web server.

```
python main.py
You: what is 10 * 10?
  [Tool: calculator] → 100
Agent: 10 * 10 equals 100.
```

Commands: `exit` / `quit` to stop, `clear` to reset memory.

---

## 7. Frontend — Step by Step

### `vite.config.js`

**Location:** `frontend/vite.config.js`

```javascript
proxy: {
  '/chat':   'http://localhost:8001',
  '/clear':  'http://localhost:8001',
  '/health': 'http://localhost:8001',
}
```

The Vite dev server runs on port 5173. Any request to `/chat`, `/clear`, or `/health` is **proxied** to the FastAPI backend on port 8001. This means:
- No CORS issues in development
- The React app just calls `/chat/stream` — it doesn't need to know the backend URL
- In production, you'd configure your web server (nginx, etc.) to do the same proxying

---

### `src/main.jsx`

The React entry point. Mounts `<App />` into `<div id="root">` in `index.html`. Uses `StrictMode` which double-renders components in development to catch side effects.

---

### `src/index.css`

Defines **CSS custom properties** (variables) used everywhere:
```css
:root {
  --bg:           #0f1117;   /* page background */
  --accent:       #6c63ff;   /* purple — buttons, borders, highlights */
  --text:         #e8eaf6;   /* main text */
  --text-muted:   #8892b0;   /* secondary text */
  --user-bubble:  #6c63ff;   /* user message background */
  --agent-bubble: #1e2235;   /* agent message background */
  ...
}
```
Changing a variable here updates the entire UI.

---

### `src/api/agent.js`

**Location:** `frontend/src/api/agent.js`  
**Purpose:** All communication with the backend. Components never call `fetch()` directly — they use these functions.

#### `fetchHealth()`
Called once on app load. Gets the model name to display in the sidebar and sets the status dot to green.

#### `streamChat({ message, threadId, onStep, onToken, onDone, onError })`
The main function. Uses the **Fetch + ReadableStream API** to read SSE events:
1. Opens a POST request to `/chat/stream`
2. Gets a `ReadableStream` from `res.body`
3. Reads chunks with `reader.read()` in a loop
4. Splits by `\n`, finds lines starting with `data: `
5. Parses the JSON and calls the appropriate callback

This is a **callback-based streaming API** — the component passes functions that get called as events arrive.

#### `clearMemory(threadId)`
Simple POST to `/clear`. Called when user clicks "Clear Chat".

---

### `src/App.jsx`

**The root component.** Owns all application state and coordinates between components.

#### State
```javascript
messages    // array of message objects [{id, role, content, steps, streaming, timestamp}]
isThinking  // boolean — true while waiting for agent response
status      // 'loading' | 'online' | 'offline' | 'thinking'
model       // string — model name from /health (shown in sidebar)
sidebarOpen // boolean — sidebar visibility
threadId    // ref — conversation thread ID (doesn't trigger re-render)
```

#### Message object shape
```javascript
{
  id:        1234567890,        // unique ID (Date.now())
  role:      'user' | 'agent', // who sent it
  content:   'The answer is…', // text (grows as tokens stream in)
  steps:     [{tool, input, output}], // tool calls made
  streaming: true | false,     // true while tokens are arriving
  error:     'error message',  // set if something went wrong
  timestamp: Date,             // when it was sent
}
```

#### `handleSend(text)` flow
1. Creates a user message → adds to `messages`
2. Creates an empty agent message placeholder → adds to `messages`
3. Calls `streamChat()` with callbacks:
   - `onStep` → appends to the agent message's `steps` array
   - `onToken` → appends to the agent message's `content` string
   - `onDone` → sets `streaming: false`
   - `onError` → sets `error` field

---

### `src/components/`

Each component has a `.jsx` file and a `.module.css` file (CSS Modules — scoped styles).

#### `Sidebar.jsx`
- Shows the list of available tools (static, hardcoded)
- Shows the model name (from `model` prop passed from App)
- Has the "Clear Chat" button
- On mobile: slides in/out as a drawer with an overlay

#### `ChatHeader.jsx`
- Shows the page title
- Shows the animated status dot:
  - 🟢 Green pulsing = online
  - 🟡 Yellow pulsing = thinking
  - 🔴 Red = offline
- Has the hamburger menu button (toggles sidebar)

#### `MessageList.jsx`
- Renders the list of `<Message>` components
- Auto-scrolls to the bottom whenever `messages` changes using `useEffect` + `ref`
- Shows `<TypingIndicator>` when `isThinking` is true and the last message has no content yet

#### `Message.jsx`
The most complex component. Handles both user and agent messages.

For **user messages**: plain text in a purple bubble.

For **agent messages**:
- Renders `content` as Markdown using `react-markdown` + `remark-gfm`
- Code blocks get syntax highlighting via `react-syntax-highlighter` (Prism, oneDark theme)
- Shows a blinking cursor `|` while `streaming: true`
- After streaming ends, shows a small pill button if tools were used: `🔧 web_search · show details`
- Clicking the pill expands `<ToolStep>` cards

#### `ToolStep.jsx`
A collapsible card showing what a tool did:
- Header: tool icon + name (e.g. "🔍 Used Web Search")
- Expandable body: Input and Output in monospace code blocks
- Collapsed by default — user clicks to expand

#### `TypingIndicator.jsx`
Three bouncing dots shown while the agent is thinking. Disappears as soon as the first token arrives.

#### `ChatInput.jsx`
- `<textarea>` that auto-resizes as you type (up to 160px)
- `Enter` sends the message
- `Shift+Enter` adds a new line
- Disabled (grayed out) while `isThinking` is true
- Send button with arrow icon

---

## 8. Data Flow — Request Lifecycle

Here is exactly what happens when you type "what is 5 * 12?" and press Enter:

```
1. User types in ChatInput.jsx
   └─ onKeyDown Enter → calls onSend("what is 5 * 12?")

2. App.jsx handleSend()
   ├─ Adds user message to state → UI shows purple bubble
   ├─ Adds empty agent message to state → placeholder
   └─ Calls streamChat() from api/agent.js

3. api/agent.js streamChat()
   └─ POST /chat/stream  {"message": "what is 5 * 12?", "thread_id": "main-session"}
      (Vite proxies this to http://localhost:8001/chat/stream)

4. server.py chat_stream()
   ├─ Validates request
   └─ Calls asyncio.to_thread(run_agent, agent, "what is 5 * 12?", "main-session")

5. agent.py run_agent()
   └─ agent.invoke({"messages": [{"role":"user","content":"what is 5 * 12?"}]})

6. LangGraph ReAct loop
   ├─ LLM sees the message + system prompt + tool descriptions
   ├─ LLM decides: use calculator tool with input "5 * 12"
   ├─ calculator("5 * 12") → "60"
   ├─ LLM sees result "60"
   └─ LLM generates final answer: "5 * 12 = 60."

7. run_agent() returns
   └─ {"output": "5 * 12 = 60.", "steps": [{"tool": "calculator", "output": "60"}]}

8. server.py event_generator() streams:
   ├─ data: {"type":"step","tool":"calculator","input":"...","output":"60"}
   ├─ data: {"type":"token","content":"5 "}
   ├─ data: {"type":"token","content":"* "}
   ├─ data: {"type":"token","content":"12 "}
   ├─ data: {"type":"token","content":"= "}
   ├─ data: {"type":"token","content":"60."}
   └─ data: {"type":"done"}

9. api/agent.js reads the stream
   ├─ onStep({tool:"calculator",...}) → App adds to agent message steps
   ├─ onToken("5 ") → App appends to agent message content → UI updates
   ├─ onToken("* ") → same...
   └─ onDone() → App sets streaming:false

10. Message.jsx renders
    ├─ Answer: "5 * 12 = 60." (as markdown)
    └─ Pill: "🔧 calculator · show details" (collapsed)
```

---

## 9. API Reference

### `GET /health`
```json
Response: {"status": "ok", "model": "llama-3.1-8b-instant"}
```

### `POST /chat`
```json
Request:  {"message": "hello", "thread_id": "main-session"}
Response: {"response": "Hi there!", "steps": []}
```

### `POST /chat/stream`
```json
Request: {"message": "what is 2+2?", "thread_id": "main-session"}

Response (SSE stream):
data: {"type": "step", "tool": "calculator", "input": "abc123", "output": "4"}
data: {"type": "token", "content": "2 "}
data: {"type": "token", "content": "+ "}
data: {"type": "token", "content": "2 "}
data: {"type": "token", "content": "= "}
data: {"type": "token", "content": "4."}
data: {"type": "done"}
```

### `POST /clear`
```json
Request:  {"thread_id": "main-session"}
Response: {"status": "memory cleared"}
```

---

## 10. How the Agent Reasons

The agent uses the **ReAct** (Reasoning + Acting) pattern:

```
Thought:  The user wants to know 5 * 12. I should use the calculator.
Action:   calculator("5 * 12")
Observation: 60
Thought:  The result is 60. I can now answer.
Answer:   5 * 12 = 60.
```

This loop is implemented as a **LangGraph state machine**:

```
[START]
   ↓
[agent node]  ← LLM generates response or tool call
   ↓
 tool call? ──YES──► [tools node] ← executes the tool
   │                      ↓
   │              returns result to agent
   │                      ↓
   └──NO──► [END]  ← returns final answer
```

The graph keeps looping between `agent` and `tools` until the LLM produces a plain text response with no tool calls.

---

## 11. Memory System

Memory is handled by **LangGraph's `MemorySaver`** — an in-memory checkpointer.

### How it works
Every conversation is identified by a `thread_id` (default: `"main-session"`). When you send a message:

1. LangGraph loads the previous state for that `thread_id`
2. Appends your new message
3. Runs the agent
4. Saves the updated state (all messages) back to memory

The LLM receives the **full conversation history** on every call, so it can refer back to earlier messages.

### Limitations
- Memory is **in-process only** — it resets when the server restarts
- All browser users share the same `thread_id` by default
- For production, replace `MemorySaver` with `SqliteSaver` or `PostgresSaver`

### Clearing memory
```python
agent.checkpointer.storage.pop(thread_id, None)
```
This removes the thread's state from the dictionary. The next message starts a fresh conversation.

---

## 12. Adding a New Tool

### Step 1 — Create the tool file
```python
# tools/my_tool.py
from langchain.tools import tool

@tool
def my_tool(input: str) -> str:
    """
    Describe what this tool does here.
    The LLM reads this docstring to decide when to use the tool.
    Input should be a description of what the input looks like.
    """
    # your logic here
    return f"Result: {input}"
```

### Step 2 — Register it
```python
# tools/__init__.py
from tools.calculator import calculator
from tools.web_search import web_search
from tools.datetime_tool import get_current_datetime
from tools.my_tool import my_tool          # ← add this

ALL_TOOLS = [calculator, web_search, get_current_datetime, my_tool]  # ← add here
```

### Step 3 — Update the system prompt (optional)
```python
# agent.py — SYSTEM_PROMPT
Available tools:
- calculator: evaluate math expressions
- web_search: search the web for current information
- get_current_datetime: get the current date and time
- my_tool: describe what it does          # ← add this
```

### Step 4 — Add the icon in the frontend (optional)
```javascript
// frontend/src/components/ToolStep.jsx
const TOOL_META = {
  calculator:           { icon: <Calculator size={13} />, label: 'Calculator' },
  web_search:           { icon: <Search size={13} />,     label: 'Web Search' },
  get_current_datetime: { icon: <Clock size={13} />,      label: 'Date & Time' },
  my_tool:              { icon: <Star size={13} />,        label: 'My Tool' },  // ← add
}
```

That's it — the agent will automatically use the new tool when appropriate.

---

## 13. Common Issues & Fixes

### "Not Found" on `/chat/stream`
**Cause:** Another application is already running on port 8001.  
**Fix:** Change the port in `server.py` and `vite.config.js` to match.

### Agent loops with repeated tool calls
**Cause:** A tool throws an exception instead of returning a string.  
**Fix:** Wrap tool logic in `try/except` and return a fallback string — never raise from a tool.

### Model decommissioned error
**Cause:** The model name in `.env` is no longer supported by Groq.  
**Fix:** Check https://console.groq.com/docs/models and update `GROQ_MODEL` in `.env`.

### Malformed tool calls (`<function=...>` format)
**Cause:** Some Groq models (e.g. `llama-3.3-70b-versatile`) generate XML-style tool calls instead of JSON.  
**Fix:** Use `llama-3.1-8b-instant` which has proper JSON tool-calling support.

### Memory not clearing
**Cause:** `agent.checkpointer.storage` key format may differ.  
**Fix:** The `clear_memory()` function uses `.pop(thread_id, None)` with a default — it silently ignores missing keys.

### Frontend shows "Offline" status dot
**Cause:** The backend server is not running or is on a different port.  
**Fix:** Start `python server.py` and confirm it says `Uvicorn running on http://0.0.0.0:8001`.
