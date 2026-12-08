# First Agent - Enterprise Application

A production-ready multi-agent AI platform with FastAPI backend, Vanilla JS frontend, and SSE streaming.

## 📋 Architecture

```
first-agent/
├── agents/              # Agent implementations
│   ├── base.py         # Shared agentic loop
│   ├── summarizer.py   # Document summarization
│   ├── researcher.py   # Multi-source research
│   ├── code_analyzer.py    # Code analysis
│   └── data_extractor.py   # Data extraction
├── api/                # FastAPI application
│   ├── main.py        # App factory
│   └── routes/
│       ├── health.py  # Health check
│       └── agents.py  # Agent execution (SSE streaming)
├── core/              # Shared utilities
│   ├── config.py     # Configuration
│   └── errors.py     # Error handling
├── schemas/          # Pydantic schemas
│   └── requests.py   # Request/response models
├── frontend/         # Vanilla JS + HTML
│   ├── index.html
│   ├── css/styles.css
│   └── js/
│       ├── app.js        # Main logic
│       └── streaming.js  # SSE handling
├── samples/         # Test data
├── requirements.txt
└── .env.example
```

## 🚀 Quick Start

### 1. Setup

```bash
cd first-agent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 2. Run

```bash
# Start the server
uvicorn api.main:app --reload --port 8000

# Open http://localhost:8000 in your browser
```

## 🏗️ Code Organization

### `core/` - Shared Utilities

**config.py**: Global constants
- `MODEL = "claude-haiku-4-5"` (pinned per course conventions)
- `MAX_ITERATIONS = 50` (safety valve)

**errors.py**: Four-category error handling
- `transient` (TimeoutError, retryable)
- `permission` (PermissionError, not retryable)
- `validation` (ValueError, not retryable)
- `internal` (Exception, not retryable)

### `agents/` - Agent Implementations

**base.py**: Shared agentic loop
```python
def run_agent_loop(user_message, tools, execute_tool_fn, system_prompt, on_event):
    # Runs until stop_reason == "end_turn"
    # Calls on_event for streaming updates
    # Returns final text
```

**Each agent module** (summarizer.py, researcher.py, etc.):
- Defines `tools` array (tool schemas)
- Implements `execute_tool()` (tool logic)
- Exports `run()` function that calls `run_agent_loop()`
- Each `run()` accepts optional `on_event` callback for streaming

### `api/` - FastAPI Application

**main.py**: App factory
- Registers routes
- Mounts static frontend
- Adds CORS middleware

**routes/agents.py**: Agent execution endpoint
```
POST /api/agents/{agent_type}
├─ Body: { "message": "..." }
└─ Returns: SSE stream
   ├─ data: {"type": "tool_start", "name": "...", "input": "..."}
   ├─ data: {"type": "tool_result", "name": "...", "result": "..."}
   ├─ data: {"type": "text", "content": "..."}
   └─ data: {"type": "done", "result": "..."}
```

### `frontend/` - Vanilla JS SPA

**index.html**: Single-page layout
- Left: Agent selection + input
- Right: Tool log + result panel

**js/streaming.js**: SSE client
- `streamAgent()` function wraps fetch with ReadableStream
- Parses SSE events and dispatches callbacks

**js/app.js**: Main UI logic
- Agent selection
- Form submission
- Event handlers
- Markdown rendering via marked.js CDN

## 🔄 Data Flow

```
User Input (UI)
    ↓
POST /api/agents/{type}
    ↓
agents/{type}.run(message, on_event)
    ↓
run_agent_loop(..., on_event)
    ├─ on_event("tool_start") → SSE
    ├─ handle_tool_call(..., on_event)
    │  ├─ on_event("tool_start") → SSE
    │  └─ on_event("tool_result") → SSE
    ├─ on_event("text") → SSE
    └─ on_event("done") → SSE
    ↓
Frontend receives SSE events, renders live updates
```

## 🛠️ Adding a New Agent

1. **Create `agents/my_agent.py`**:
```python
from agents.base import run_agent_loop

SYSTEM_PROMPT = "..."
tools = [...]

def execute_tool(tool_name, tool_input):
    if tool_name == "my_tool":
        # Implement logic
        return json.dumps(result)
    raise ValueError(f"Unknown tool: {tool_name}")

def run(message, on_event=None):
    return run_agent_loop(message, tools, execute_tool, SYSTEM_PROMPT, on_event)
```

2. **Register in `agents/__init__.py`**:
```python
from agents import my_agent

AGENTS = {
    # ...existing agents...
    "my-agent": my_agent,
}

AGENT_INFO = {
    # ...existing info...
    "my-agent": {
        "name": "My Agent",
        "description": "...",
        "tools": ["tool1", "tool2"]
    },
}
```

3. The API and UI automatically discover it!

## 📡 SSE Event Types

| type | payload | Usage |
|------|---------|-------|
| `tool_start` | `{name, input}` | Show tool being called |
| `tool_result` | `{name, result}` | Show tool result |
| `text` | `{content}` | Append to result panel |
| `done` | `{result}` | Mark complete |
| `error` | `{message}` | Show error |

## 🧪 Testing

### Manual API Tests

```bash
# Health check
curl http://localhost:8000/health

# List agents
curl http://localhost:8000/api/agents

# Run agent (SSE)
curl -X POST http://localhost:8000/api/agents/summarizer \
  -H "Content-Type: application/json" \
  -d '{"message":"summarize samples/research_paper.txt"}'
```

### Frontend Testing

1. Open http://localhost:8000
2. Select an agent
3. Enter a message
4. Watch live tool calls stream in the left panel
5. See final result in the right panel

## 🔐 Security Considerations

- Never commit `.env` with real API keys
- Use environment variables only
- SSE responses include CORS headers for browser compatibility
- Input validation happens at Pydantic schema layer
- Tool execution errors are categorized and handled safely

## 📊 Performance

- **Concurrency**: Agents run in background threads, freeing up async loop
- **Streaming**: SSE provides real-time feedback while agent runs
- **Caching**: Static frontend served once, reduces API calls
- **Timeouts**: 120s per agent execution (configurable)

## 🚢 Deployment

### Docker

```dockerfile
FROM python:3.13-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
ENV ANTHROPIC_API_KEY=...

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables

```bash
ANTHROPIC_API_KEY       # Required
API_PORT               # Default: 8000
API_HOST               # Default: 0.0.0.0
DEBUG                  # Default: false
```

## 📚 Course Conventions

✅ **Model Pinning**: All agents use `claude-haiku-4-5`  
✅ **Error Schema**: Four categories enforced across all code  
✅ **Loop Exit**: `stop_reason == "end_turn"` only  
✅ **Message Order**: Assistant → tools → user results  
✅ **No Secrets**: Only mock data in samples  

## 🔗 Related

- Parent project: `/Users/ankitsinghal/AI_workspace/Claude_CCAF`
- Plan file: `/Users/ankitsinghal/.claude/plans/snoopy-moseying-bachman.md`
- Course guide: `../docs/agent-guide.md`

---

**Built with** ❤️ **following Claude Certified Architect conventions**
