# LangChain AI Agent

A fully functional AI agent built with LangChain that follows a **Thought → Action → Observation → Answer** reasoning loop.

## Features

- **ReAct-style reasoning** — the agent thinks before acting
- **Conversation memory** — remembers the last 10 exchanges
- **3 built-in tools:**
  - `calculator` — evaluates math expressions
  - `web_search` — searches the web via DuckDuckGo (no API key needed)
  - `get_current_datetime` — returns current date/time
- **Extensible** — add new tools in `tools/`

## Project Structure

```
├── main.py              # CLI entry point
├── server.py            # FastAPI web server (REST + SSE)
├── agent.py             # Agent builder (LLM + memory + tools)
├── tools/
│   ├── __init__.py      # Exports ALL_TOOLS list
│   ├── calculator.py    # Math expression evaluator
│   ├── web_search.py    # DuckDuckGo web search
│   └── datetime_tool.py # Current date/time
├── frontend/            # React + Vite frontend
│   ├── src/
│   │   ├── App.jsx      # Main application component
│   │   ├── components/  # UI components
│   │   └── api/         # Backend API calls
│   └── package.json
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md            # This file
└── DOCUMENTATION.md     # Comprehensive project documentation
```

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure environment
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### 3a. Run the CLI agent
```bash
python main.py
```

### 3b. Run the web UI (recommended)
```bash
python server.py
```
Then open **http://localhost:8000** in your browser.

## Example Session

```
You: What is 25 * 48 + 100?
Agent: [uses calculator tool]
       25 * 48 + 100 = 1300

You: What's today's date?
Agent: [uses datetime tool]
       Today is 2026-05-04

You: Search for the latest Python version
Agent: [uses web_search tool]
       The latest stable Python version is 3.12.x ...

You: What did I ask you first?
Agent: [uses memory]
       You first asked me to calculate 25 * 48 + 100.
```

## Adding a Custom Tool

Create a new file in `tools/` and register it:

```python
# tools/my_tool.py
from langchain.tools import tool

@tool
def my_tool(input: str) -> str:
    """Describe what this tool does. The agent reads this description."""
    return f"Result for: {input}"
```

Then add it to `tools/__init__.py`:
```python
from tools.my_tool import my_tool
ALL_TOOLS = [calculator, web_search, get_current_datetime, my_tool]
```

## Configuration

| Variable | Default | Description |
|---|---|---|
| `GROQ_API_KEY` | required | Your Groq API key |
| `GROQ_MODEL` | `llama-3.1-8b-instant` | Model to use |

## 🐳 Docker Deployment

Run with Docker in one command:

```bash
docker-compose up -d
```

See [DOCKER.md](DOCKER.md) for detailed Docker documentation.

## 🚀 CI/CD & Deployment

- **GitHub Actions**: Automated testing and deployment
- **Docker**: Production-ready containerization
- **Multi-platform**: Deploy to AWS, GCP, Azure, and more

See [DEPLOYMENT.md](DEPLOYMENT.md) for complete deployment guide.

## 📚 Documentation

- [README.md](README.md) - Quick start guide (this file)
- [DOCUMENTATION.md](DOCUMENTATION.md) - Comprehensive project documentation
- [DOCKER.md](DOCKER.md) - Docker deployment guide
- [GITHUB_ACTIONS.md](GITHUB_ACTIONS.md) - CI/CD pipeline documentation
- [DEPLOYMENT.md](DEPLOYMENT.md) - Multi-platform deployment guide
