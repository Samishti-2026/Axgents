# 🤖 Axgent - AI Agent with LangChain & Groq

A production-ready AI agent built with LangChain and Groq, featuring a modern React frontend, comprehensive CI/CD, and automated dependency management.

[![CI](https://github.com/YOUR_USERNAME/Axgent/workflows/CI/badge.svg)](https://github.com/YOUR_USERNAME/Axgent/actions)
[![Security](https://github.com/YOUR_USERNAME/Axgent/workflows/Enhanced%20Security%20Scans/badge.svg)](https://github.com/YOUR_USERNAME/Axgent/actions)

## ✨ Features

- 🤖 **AI-Powered Agent** - ReAct-style reasoning with Thought → Action → Observation → Answer loop
- 🧠 **Conversation Memory** - Remembers last 10 exchanges for context-aware responses
- 🔧 **Multiple Tools** - Calculator, DateTime, Web Search (DuckDuckGo)
- 🎨 **Modern UI** - React 18 with Vite, CSS Modules, and real-time streaming
- ⚡ **Fast Responses** - Powered by Groq's lightning-fast LLM inference
- 🐳 **Docker Ready** - Multi-stage builds optimized for production
- 🔒 **Security First** - 8-layer security scanning with automated vulnerability detection
- 🤖 **Auto Updates** - Dependabot for automated dependency management
- 🚀 **CI/CD** - GitHub Actions for automated testing, security scanning, and deployment

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Groq API key ([Get one free here](https://console.groq.com))

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/Axgent.git
cd Axgent

# 2. Set up environment variables
cp .env.example .env
# Edit .env and add your GROQ_API_KEY

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Install frontend dependencies
cd frontend && npm install && cd ..

# 5. Run the application
python server.py
```

Open **http://localhost:8001** in your browser 🎉

### Docker Quick Start

```bash
# Build and run with Docker Compose
docker-compose up --build

# Or use the build scripts
# Windows
.\scripts\build-docker.ps1

# Linux/Mac
./scripts/build-docker.sh
```

## 📁 Project Structure

```
Axgent/
├── agent.py                 # AI agent core logic (ReAct reasoning)
├── server.py                # FastAPI server with SSE streaming
├── main.py                  # CLI interface
├── tools/                   # Agent tools
│   ├── calculator.py        # Math expression evaluator
│   ├── datetime_tool.py     # Current date/time
│   └── web_search.py        # DuckDuckGo search (no API key)
├── frontend/                # React 18 + Vite frontend
│   ├── src/
│   │   ├── components/      # UI components
│   │   ├── api/             # API client
│   │   └── App.jsx          # Main application
│   └── package.json
├── scripts/                 # Utility scripts
│   ├── build-docker.ps1     # Windows Docker build
│   ├── build-docker.sh      # Linux/Mac Docker build
│   ├── validate-workflows.py # CI/CD validation
│   └── test-dependabot.py   # Dependabot testing
├── docs/                    # Documentation
│   ├── DEPENDABOT_MASTERCLASS.md  # Complete Dependabot guide
│   ├── DOCKER_BUILD_GUIDE.md      # Docker deployment
│   ├── QUICK_REFERENCE.md         # One-page reference
│   └── DEPLOYMENT_CHECKLIST.md    # Production deployment
├── .github/
│   ├── workflows/           # CI/CD pipelines
│   │   ├── ci.yml           # Basic CI
│   │   ├── ci-cd-complete.yml # Full pipeline
│   │   ├── security-enhanced.yml # 8-layer security
│   │   └── auto-merge.yml   # Auto-merge Dependabot
│   └── dependabot.yml       # Dependency updates config
├── requirements.txt         # Python dependencies
├── requirements-dev.txt     # Dev dependencies
├── Dockerfile               # Multi-stage production build
└── docker-compose.yml       # Docker orchestration
```

## 🛠️ Tech Stack

### Backend
- **Python 3.11+** - Core language
- **LangChain** - AI agent framework with ReAct reasoning
- **Groq** - Ultra-fast LLM inference (Llama 3.1 8B)
- **FastAPI** - Modern async web framework
- **Uvicorn** - High-performance ASGI server

### Frontend
- **React 18** - UI library with hooks
- **Vite** - Lightning-fast build tool
- **CSS Modules** - Scoped component styling
- **React Markdown** - Markdown rendering with syntax highlighting
- **Lucide React** - Beautiful icon library

### DevOps & Security
- **Docker** - Multi-stage containerization
- **GitHub Actions** - CI/CD automation
- **Dependabot** - Automated dependency updates (weekly)
- **CodeQL** - Advanced security analysis
- **Trivy** - Vulnerability scanning
- **OSSF Scorecard** - Supply chain security
- **Gitleaks** - Secret detection

## 🔧 Available Tools

| Tool | Description | Example Usage |
|------|-------------|---------------|
| **Calculator** | Evaluate mathematical expressions | "What is 25 * 48 + 100?" |
| **DateTime** | Get current date and time | "What time is it?" |
| **Web Search** | Search the web via DuckDuckGo | "Search for Python 3.12 features" |

### Adding Custom Tools

Create a new tool in `tools/`:

```python
# tools/my_tool.py
from langchain.tools import tool

@tool
def my_tool(query: str) -> str:
    """Describe what this tool does. The agent reads this."""
    return f"Result for: {query}"
```

Register it in `tools/__init__.py`:
```python
from tools.my_tool import my_tool
ALL_TOOLS = [calculator, web_search, get_current_datetime, my_tool]
```

## 📡 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/chat` | POST | Send message to agent (SSE streaming) |
| `/health` | GET | Health check endpoint |
| `/` | GET | Serve frontend (production mode) |

### Example API Usage

```bash
# Send a message to the agent
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is 25 * 4?"}'
```

## 🔐 Environment Variables

| Variable | Required | Description | Default |
|----------|----------|-------------|---------|
| `GROQ_API_KEY` | ✅ Yes | Your Groq API key | - |
| `GROQ_MODEL` | ❌ No | Groq model to use | `llama-3.1-8b-instant` |
| `PORT` | ❌ No | Server port | `8001` |

## 💬 Example Session

```
You: What is 25 * 48 + 100?
Agent: [uses calculator tool]
       The result is 1,300

You: What's today's date?
Agent: [uses datetime tool]
       Today is Friday, May 8, 2026

You: Search for the latest Python version
Agent: [uses web_search tool]
       The latest stable Python version is 3.12.3, released in April 2024...

You: What did I ask you first?
Agent: [uses conversation memory]
       You first asked me to calculate 25 * 48 + 100.
```

## 🐳 Docker Deployment

### Development
```bash
docker-compose -f docker-compose.dev.yml up
```

### Production
```bash
docker-compose up -d
```

### Manual Build
```bash
# Build image
docker build -t axgent:latest .

# Run container
docker run -p 8001:8001 -e GROQ_API_KEY=your_key axgent:latest
```

See **[docs/DOCKER_BUILD_GUIDE.md](docs/DOCKER_BUILD_GUIDE.md)** for detailed instructions.

## 🚀 CI/CD Pipeline

### Automated Workflows

- **CI Pipeline** - Runs on every PR and push
  - Python linting (Ruff), type checking (mypy)
  - Frontend build and tests
  - CodeQL security analysis

- **Security Scanning** - 8-layer protection
  - Trivy vulnerability scanning
  - pip-audit & Safety (Python)
  - npm audit (JavaScript)
  - OSSF Scorecard (supply chain)
  - Gitleaks (secret detection)
  - License compliance checking

- **Dependabot** - Automated updates every Monday
  - 09:00 ET - Python dependencies
  - 09:30 ET - npm dependencies
  - 10:00 ET - Docker images
  - 10:30 ET - GitHub Actions

- **Auto-Merge** - Safe updates merge automatically
  - ✅ All patch updates
  - ✅ Dev tool minor updates
  - ⚠️ Manual review for major updates

See **[docs/QUICK_REFERENCE.md](docs/QUICK_REFERENCE.md)** for workflow details.

## 📚 Documentation

| Document | Description |
|----------|-------------|
| **[Quick Reference](docs/QUICK_REFERENCE.md)** | One-page reference guide |
| **[Dependabot Masterclass](docs/DEPENDABOT_MASTERCLASS.md)** | Complete Dependabot guide (74 KB) |
| **[Docker Build Guide](docs/DOCKER_BUILD_GUIDE.md)** | Docker setup and deployment |
| **[Deployment Checklist](docs/DEPLOYMENT_CHECKLIST.md)** | Production deployment steps |
| **[Workflow Validation](docs/WORKFLOW_VALIDATION.md)** | CI/CD workflow details |

## 🧪 Development

### Run Tests
```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run Python tests
pytest

# Run linting
ruff check .
black --check .
mypy agent.py server.py main.py

# Frontend tests
cd frontend
npm run build
npm audit
```

### Validate Workflows
```bash
python scripts/validate-workflows.py
```

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow PEP 8 for Python code
- Use ESLint/Prettier for JavaScript
- Write tests for new features
- Update documentation as needed

## 🔒 Security

### Security Features
- ✅ **8-layer security scanning** - Comprehensive vulnerability detection
- ✅ **Automated dependency updates** - Weekly Dependabot PRs
- ✅ **Vulnerability blocking** - High/critical CVEs blocked automatically
- ✅ **License compliance** - GPL licenses blocked
- ✅ **Secret scanning** - Gitleaks prevents credential leaks
- ✅ **Supply chain security** - OSSF Scorecard monitoring

### Reporting Security Issues
Please report security vulnerabilities to: security@example.com

See **[SECURITY.md](SECURITY.md)** for our security policy.

## 📊 Project Stats

- **Languages**: Python, JavaScript
- **Frameworks**: LangChain, FastAPI, React
- **CI/CD**: GitHub Actions (7 workflows)
- **Security**: 8-layer scanning
- **Documentation**: 182 KB across 10+ files
- **Docker**: Multi-stage optimized builds

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [LangChain](https://github.com/langchain-ai/langchain) - AI agent framework
- [Groq](https://groq.com) - Ultra-fast LLM inference
- [FastAPI](https://fastapi.tiangolo.com) - Modern web framework
- [React](https://react.dev) - UI library
- [Vite](https://vitejs.dev) - Build tool

## 🌟 Star History

If you find this project useful, please consider giving it a star ⭐

---

**Built with ❤️ using LangChain, Groq, and React**

**Questions?** Open an issue or check the [documentation](docs/)
